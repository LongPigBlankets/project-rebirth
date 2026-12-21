//! Snapshot finalisation runs on Godot's main thread. Input arrays belong
//! to this publication. Live nested arrays and dictionaries are borrowed
//! during the call only. Keep earlier generations valid for delayed reads.
use godot::builtin::{AnyArray, AnyDictionary};
use godot::prelude::*;

/// Freeze only the deep duplicate. Never freeze a container owned by gameplay.
fn seal(v: &Variant) {
    match v.get_type() {
        VariantType::ARRAY => {
            let a = v.to::<AnyArray>();
            for child in a.iter_shared() {
                seal(&child);
            }
            v.call("make_read_only", &[]);
        }
        VariantType::DICTIONARY => {
            let d = v.to::<AnyDictionary>();
            for (_, child) in d.iter_shared() {
                seal(&child);
            }
            let _ = d.into_read_only();
        }
        _ => {}
    }
}
fn detach(value: &Variant) -> Variant {
    let copy = value.call("duplicate", &[true.to_variant()]);
    seal(&copy);
    copy
}

// The adapter already has to inspect each live property while assembling
// a row. Use its dirty bits to avoid a second walk of the entire population
// via the Variant API. Only these slots may still alias mutable gameplay data.
// Slot numbers must match SnapshotRecord.Row.
const RARE: usize = 7;
const ROUTE: usize = 10;

pub fn people(batch: VarArray, masks: &[i32]) {
    assert_eq!(batch.len(), masks.len());
    for (candidate, &mask) in batch.iter_shared().zip(masks) {
        let mut row = candidate.to::<VarArray>();
        for index in [RARE, ROUTE] {
            if mask & (1 << index) == 0 {
                continue;
            }
            let value = row.at(index);
            let copy = if index == RARE {
                detach(&value)
            } else {
                value.call("duplicate", &[])
            };
            row.set(index, &copy);
        }
    }
}

/// Each changed site owns a fresh outer array. Replace the live references
/// in that array and freeze it before any reader can see the generation.
pub fn buildings(batch: VarArray) {
    for candidate in batch.iter_shared() {
        let mut row = candidate.to::<VarArray>();
        for i in 0..row.len() {
            row.set(i, &detach(&row.at(i)));
        }
        let _ = row.into_read_only();
    }
}

// One immutable generation per snapshot. Each pair contains private,
// detached containers. Clone only handles for unchanged columns. The frame
// owns no live actors, world, previous frame or mutable reader-visible view.
#[derive(GodotClass)]
#[class(no_init, base=RefCounted)]
pub struct RebirthWorkFrame {
    cells: Vec<Variant>,
}

impl RebirthWorkFrame {
    pub fn publish(previous: Option<Gd<Self>>, count: i32, edits: VarDictionary) -> Gd<Self> {
        let size = count.max(0) as usize * 2;
        if let Some(old) = &previous
            && edits.is_empty()
            && old.bind().cells.len() == size
        {
            return old.clone();
        }
        let mut cells = previous
            .map(|old| old.bind().cells.clone())
            .unwrap_or_default();
        cells.resize_with(size, Variant::nil);
        for (key, value) in edits.iter_shared() {
            let index = key.to::<u32>() as usize;
            // Even cells are work intervals, odd cells are skill practice.
            // Do not traverse or freeze the nested structure again until read.
            cells[index] = if index.is_multiple_of(2) {
                value.to::<AnyArray>().duplicate_deep().to_variant()
            } else {
                value.to::<AnyDictionary>().duplicate_deep().to_variant()
            };
        }
        Gd::from_object(Self { cells })
    }
}

#[godot_api]
impl RebirthWorkFrame {
    #[func]
    fn read_work(&self, slot: i32) -> VarArray {
        let start = slot as usize * 2;
        let mut pair = VarArray::new();
        for value in &self.cells[start..start + 2] {
            pair.push(&detach(value));
        }
        pair
    }

    // Diagnostic only. Compare values without filling UI detail caches.
    #[func]
    fn work_differences(&self, previous: Gd<Self>) -> PackedByteArray {
        let old = previous.bind();
        let mut flags = PackedByteArray::new();
        for (slot, pair) in self.cells.as_chunks::<2>().0.iter().enumerate() {
            let history = old.cells.get(2 * slot) != Some(&pair[0]);
            let practice = old.cells.get(2 * slot + 1) != Some(&pair[1]);
            flags.push(u8::from(history) | (u8::from(practice) << 1));
        }
        flags
    }
}
