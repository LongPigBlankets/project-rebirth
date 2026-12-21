//! Staffing is a public projection, separate from the live job claims.
//! Service interruptions keep the post occupied but do not count as work.
use godot::prelude::Vector3;
use std::collections::{BTreeMap, BTreeSet};

/// Live crew membership is independent of displayed staffing (which also
/// counts suspended jobs). Multiple changes to one slot commit in order.
#[derive(Default)]
pub struct Crews {
    posts: Vec<i64>,
    members: BTreeMap<i64, BTreeSet<usize>>,
}

impl Crews {
    pub fn update(&mut self, size: usize, reset: bool, edits: &[i64]) -> Option<Vec<i64>> {
        let (changes, tail) = edits.as_chunks::<2>();
        if !tail.is_empty()
            || changes.iter().any(|[slot, _]| *slot as usize >= size)
            || (!reset && self.posts.len() != size)
        {
            return None;
        }
        if reset {
            self.posts = vec![-1; size];
            self.members.clear();
        }
        let mut dirty = BTreeSet::new();
        for &[slot, post] in changes {
            let index = slot as usize;
            let prior = std::mem::replace(&mut self.posts[index], post);
            if prior == post {
                continue;
            }
            if prior >= 0 {
                self.members.get_mut(&prior)?.remove(&index);
                dirty.insert(prior);
            }
            if post >= 0 {
                self.members.entry(post).or_default().insert(index);
                dirty.insert(post);
            }
        }
        let mut result = Vec::new();
        for id in dirty {
            let members = self.members.get(&id)?;
            result.extend([id, members.len() as i64]);
            result.extend(members.iter().map(|&i| i as i64));
            if members.is_empty() {
                self.members.remove(&id);
            }
        }
        Some(result)
    }
}

#[derive(Default)]
pub struct Roster {
    rows: Vec<[i64; 3]>,
    counts: BTreeMap<i64, [i64; 2]>,
}

fn adjust(delta: &mut BTreeMap<i64, [i64; 2]>, [post, saved, active]: [i64; 3], n: i64) {
    if post >= 0 {
        let row = delta.entry(post).or_default();
        row[0] += n;
        row[1] += active * n;
    }
    if saved >= 0 && saved != post {
        delta.entry(saved).or_default()[0] += n;
    }
}

impl Roster {
    /// Only publish changed totals. Zero removes the building from the view.
    pub fn publish(&mut self, n: usize, edits: &[i64]) -> Vec<i64> {
        let (rows, tail) = edits.as_chunks::<4>();
        if !tail.is_empty() || rows.iter().any(|r| r[0] as usize >= n) {
            return vec![];
        }
        let mut delta = BTreeMap::new();
        while self.rows.len() > n {
            adjust(&mut delta, self.rows.pop().unwrap(), -1);
        }
        self.rows.resize(n, [-1, -1, 0]);
        for &[slot, post, saved, active] in rows {
            let row = &mut self.rows[slot as usize];
            adjust(&mut delta, *row, -1);
            *row = [post, saved, active];
            adjust(&mut delta, *row, 1);
        }
        let mut out = vec![];
        for (id, [assigned, working]) in delta {
            if assigned == 0 && working == 0 {
                continue;
            }
            let total = self.counts.entry(id).or_default();
            total[0] += assigned;
            total[1] += working;
            out.extend([id, total[0], total[1]]);
            if total[0] == 0 {
                self.counts.remove(&id);
            }
        }
        out
    }
}

// Initial inventory and workplace reservations for the serial priority pass.
// Exclude the active chooser. Subsequent updates become visible immediately.
pub fn claims(entries: &[i64]) -> Vec<i64> {
    let mut counts = BTreeMap::<(i64, i64), i64>::new();
    for &[pile, units, post] in entries.as_chunks::<3>().0 {
        if pile >= 0 {
            *counts.entry((0, pile)).or_default() += units;
        }
        if post >= 0 {
            *counts.entry((1, post)).or_default() += 1;
        }
    }
    counts
        .into_iter()
        .flat_map(|((kind, id), n)| [kind, id, n])
        .collect()
}

pub fn occupancy(points: &[Vector3], size: f32) -> Vec<i32> {
    let mut counts = BTreeMap::<(i32, i32), i32>::new();
    for &p in points {
        let x = (p.x / size).floor();
        let z = (p.z / size).floor();
        let center = Vector3::new((x + 0.5) * size, 0., (z + 0.5) * size);
        if p.distance_to(center) < 1.0 {
            *counts.entry((x as i32, z as i32)).or_default() += 1;
        }
    }
    counts
        .into_iter()
        .flat_map(|((x, z), n)| [x, z, n])
        .collect()
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn crew_assignment_order_reassignment_and_reset() {
        let mut c = Crews::default();
        assert_eq!(
            c.update(4, true, &[3, 7, 1, 7, 2, 8]).unwrap(),
            [7, 2, 1, 3, 8, 1, 2]
        );
        assert_eq!(
            c.update(4, false, &[1, -1, 2, 7, 0, 8, 0, 7]).unwrap(),
            [7, 3, 0, 2, 3, 8, 0]
        );
        assert!(c.update(4, false, &[0, 7]).unwrap().is_empty());
        assert!(c.update(4, false, &[1, 7, 9, 8]).is_none());
        assert_eq!(c.update(4, false, &[2, -1]).unwrap(), [7, 2, 0, 3]);
        assert_eq!(c.update(1, true, &[0, 4]).unwrap(), [4, 1, 0]);
        assert!(c.update(0, true, &[]).unwrap().is_empty());
    }

    #[test]
    fn suspension_duplicates_and_deletion() {
        let mut r = Roster::default();
        assert_eq!(r.publish(2, &[0, 9, 9, 1, 1, -1, 9, 0]), [9, 2, 1]);
        assert!(r.publish(2, &[1, 9, -1, 0]).is_empty());
        assert_eq!(r.publish(1, &[0, 4, 9, 0]), [4, 1, 0, 9, 1, 0]);
        assert_eq!(r.publish(0, &[]), [4, 0, 0, 9, 0, 0]);
    }
    #[test]
    fn duplicate_claims_and_strict_rest_radius() {
        assert_eq!(claims(&[7, 1, 7, 7, 2, -1]), [0, 7, 3, 1, 7, 1]);
        let p = Vector3::new(-1., 0., 1.);
        assert_eq!(occupancy(&[p, p, p + Vector3::RIGHT], 2.), [-1, 0, 2]);
    }
}
