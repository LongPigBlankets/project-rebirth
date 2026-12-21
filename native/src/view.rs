//! Detached high-frequency columns. Only the UI constructs the Godot
//! arrays needed for poses, inspector panels and building query records.
use crate::{
    dispatch::Population,
    factory::Factory,
    movement::{Person, V},
    pack,
};
use godot::prelude::*;
use std::{collections::HashMap, rc::Rc};

#[derive(Clone, Default)]
struct Hot {
    slot: usize,
    motion: [f64; 5],
    state: [f64; 6],
    activity: GString,
    // Cursor is captured by value. Movement can continue, replace a route
    // or reorder the whole roster without changing a held snapshot.
    route: Option<(Rc<[V]>, usize)>,
}

impl Hot {
    fn project(&self, base: VarArray) -> VarArray {
        // SnapshotRecord.Row. Never write into the prior row or its caches.
        let mut row = base.duplicate_shallow();
        let [x, y, z, animation, retry] = self.motion;
        let [flags, work_time, fear, warmth, progress, uphill] = self.state;
        let flags = flags as i32;
        let path = if let Some((points, head)) = &self.route {
            let tail: PackedVector3Array = points[*head..].iter().copied().map(pack).collect();
            row.set(10, &tail.to_variant());
            tail
        } else {
            row.at(10).to::<PackedVector3Array>()
        };
        let next = path
            .as_slice()
            .first()
            .map_or_else(Variant::nil, ToGodot::to_variant);
        let point = Vector3::new(x as f32, y as f32, z as f32);
        let pose = varray![
            point,
            flags & 1 != 0,
            work_time,
            animation,
            flags & 2 != 0,
            flags & 4 != 0,
            fear,
            &next
        ];
        let timers = varray![
            (self.slot * 4) as i64,
            &self.activity,
            retry,
            warmth,
            progress,
            uphill
        ];
        row.set(5, &pose.into_read_only().to_variant());
        row.set(6, &timers.to_variant());
        row.set(13, &Variant::nil());
        row.set(14, &Variant::nil());
        row
    }
}

struct Site {
    progress: f64,
    status: GString,
    batches: i64,
    construction: f64,
    working: bool,
    starts: i64,
    batch: i64,
    floor: f64,
    plot: i64,
}

impl Site {
    fn project(&self) -> VarArray {
        varray![
            self.progress,
            &self.status,
            self.batches,
            self.construction,
            self.working,
            self.starts,
            self.batch,
            self.floor,
            self.plot
        ]
    }
}

// Private per-generation state. Rc shares untouched values without
// retaining a chain of previous frames or any mutable simulation objects.
#[derive(GodotClass)]
#[class(no_init,base=RefCounted)]
pub struct RebirthViewFrame {
    actors: HashMap<i64, Rc<Hot>>,
    sites: Vec<(i64, Site)>,
    progress: Vec<(i64, f64)>,
}

impl RebirthViewFrame {
    #[allow(clippy::too_many_arguments)]
    pub fn publish(
        population: &Population,
        people: &[Person],
        factory: &Factory,
        previous: Option<Gd<Self>>,
        keys: &[i64],
        mut edits: &[f64],
        labels: &[GString],
        buildings: VarArray,
        progress_ids: &[i64],
    ) -> Gd<Self> {
        let mut actors = previous
            .map(|v| v.bind().actors.clone())
            .unwrap_or_default();
        let mut strings = labels.iter();
        // SnapshotRecord.stage_actor packs slot, final flags and field mask.
        // Copy only edited rows. Neither a held frame nor the live population
        // can change the values inherited from a previous publication.
        for &[id, code] in keys.as_chunks::<2>().0 {
            if code < 0 {
                actors.remove(&id);
                continue;
            }
            let slot = (code >> 13) as usize;
            let mask = code & 1023;
            let hot = Rc::make_mut(actors.entry(id).or_insert_with(|| {
                assert_eq!(mask & 255, 255, "partial initial actor row");
                Rc::default()
            }));
            hot.slot = slot;
            hot.state[0] = ((code >> 10) & 7) as f64;
            for (i, column) in hot.state.iter_mut().enumerate().skip(1) {
                if mask & (1 << i) != 0 {
                    let (&value, rest) = edits.split_first().expect("missing view column");
                    *column = value;
                    edits = rest;
                }
            }
            if mask & 64 != 0 {
                hot.activity = strings.next().expect("missing activity").clone();
            }
            if mask & 256 != 0 {
                hot.motion = population.0[slot].motion.expect("missing solved pose");
            } else if mask & 1 != 0 {
                let (&pose, rest) = edits
                    .split_first_chunk::<5>()
                    .expect("missing pose override");
                hot.motion = pose;
                edits = rest;
            }
            if mask & 512 != 0 {
                let (&index, rest) = edits.split_first().expect("missing path slot");
                edits = rest;
                hot.route = if index < 0. {
                    None
                } else {
                    let person = &people[index as usize];
                    Some((Rc::clone(&person.path), person.head))
                };
            }
        }
        assert!(edits.is_empty() && strings.next().is_none());
        let mut sites = Vec::with_capacity(buildings.len());
        for item in buildings.iter_shared() {
            let row = item.to::<VarArray>();
            let frame = row.at(2).to::<VarArray>();
            let observed = frame.at(0);
            let progress = if observed.is_nil() {
                factory
                    .progress(row.at(1).to::<i64>())
                    .expect("missing production slot")
            } else {
                observed.to()
            };
            sites.push((
                row.at(0).to::<i64>(),
                Site {
                    progress,
                    status: frame.at(1).to(),
                    batches: frame.at(2).to(),
                    construction: frame.at(3).to(),
                    working: frame.at(4).to(),
                    starts: frame.at(5).to(),
                    batch: frame.at(6).to(),
                    floor: frame.at(7).to(),
                    plot: frame.at(8).to(),
                },
            ));
        }
        // Keep only the scalar that differs from the immutable site row.
        // A delayed UI read must never query the then-current factory.
        let progress = progress_ids
            .as_chunks::<2>()
            .0
            .iter()
            .map(|&[id, owner]| (id, factory.progress(owner).expect("missing site progress")))
            .collect();
        Gd::from_object(Self {
            actors,
            sites,
            progress,
        })
    }
}

#[godot_api]
impl RebirthViewFrame {
    #[func]
    fn actor_row(&self, id: i64, base: VarArray) -> VarArray {
        if let Some(hot) = self.actors.get(&id) {
            hot.project(base)
        } else {
            base
        }
    }

    #[func]
    fn actor_rows(&self, base: VarDictionary) -> VarDictionary {
        let mut copy = base.duplicate_shallow();
        for (&id, hot) in &self.actors {
            copy.set(id, &hot.project(base.at(id).to::<VarArray>()));
        }
        copy
    }

    #[func]
    fn site_rows(&self) -> VarDictionary {
        let mut rows = VarDictionary::new();
        for &(id, value) in &self.progress {
            rows.set(id, value);
        }
        for (id, site) in &self.sites {
            rows.set(*id, &site.project());
        }
        rows
    }
}
