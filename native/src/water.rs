//! One ordered service pass. Sources retain catalogue and bank order.
//! Door ownership lasts for the pass. A store claim instead follows the
//! actor's live source, including retries, failed trips and releases.
use godot::prelude::Vector3;
use std::collections::HashMap;

#[derive(Clone)]
struct Point {
    center: Vector3,
    cell: i64,
    region: i64,
    store: i64,
}

#[derive(Default)]
pub struct Water {
    points: Vec<Point>,
    owners: HashMap<i64, i64>,
    source: HashMap<i64, i64>,
    claims: HashMap<i64, i64>,
    stock: HashMap<i64, i64>,
}

impl Water {
    // Rows are [cell, region, store or -1, current owner or -1].
    pub fn reset(&mut self, centers: &[Vector3], data: &[i64]) -> bool {
        *self = Self::default();
        if data.len() != centers.len() * 4 {
            return false;
        }
        for (&center, &[cell, region, store, owner]) in centers.iter().zip(data.as_chunks::<4>().0)
        {
            if owner >= 0 {
                self.owners.insert(cell, owner);
            }
            if region > 0 {
                self.points.push(Point {
                    center,
                    cell,
                    region,
                    store,
                });
            }
        }
        true
    }

    pub fn choose(
        &mut self,
        actor: i64,
        from: Vector3,
        region: i64,
        balances: &[i64],
        edits: &[i64],
    ) -> Option<[i64; 2]> {
        if region <= 0 || !edits.len().is_multiple_of(2) || !balances.len().is_multiple_of(2) {
            return None;
        }
        for &[person, store] in edits.as_chunks::<2>().0 {
            if let Some(old) = self.source.remove(&person) {
                *self.claims.entry(old).or_default() -= 1;
            }
            if store >= 0 {
                self.source.insert(person, store);
                *self.claims.entry(store).or_default() += 1;
            }
        }
        self.stock.clear();
        for &[store, amount] in balances.as_chunks::<2>().0 {
            let own = i64::from(self.source.get(&actor) == Some(&store));
            let available = amount - self.claims.get(&store).copied().unwrap_or(0) + own;
            if available > 0 {
                self.stock.insert(store, available);
            }
        }
        let mut best = f32::INFINITY;
        let mut choice = None;
        for p in &self.points {
            if p.region != region || (p.store >= 0 && !self.stock.contains_key(&p.store)) {
                continue;
            }
            let d = from.distance_squared_to(p.center);
            if d < best && self.owners.get(&p.cell).is_none_or(|&id| id == actor) {
                best = d;
                choice = Some([p.cell, p.store]);
            }
        }
        if let Some([cell, _]) = choice {
            self.owners.insert(cell, actor);
        }
        choice
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn storage_first_ties_own_retry_and_release() {
        let mut w = Water::default();
        let points = [
            Vector3::LEFT,
            Vector3::RIGHT,
            Vector3::ZERO,
            Vector3::RIGHT,
            Vector3::LEFT * 2.,
        ];
        assert!(w.reset(
            &points,
            &[
                1, 1, 50, -1, 2, 1, 50, -1, 3, 2, -1, -1, 2, 1, -1, -1, 5, 1, -1, -1
            ]
        ));
        let stock = [50, 1];
        assert_eq!(w.choose(7, Vector3::ZERO, 1, &stock, &[]), Some([1, 50]));
        assert_eq!(
            w.choose(7, Vector3::ZERO, 1, &stock, &[7, 50]),
            Some([1, 50])
        );
        assert_eq!(w.choose(8, Vector3::ZERO, 1, &stock, &[]), Some([2, -1]));
        assert_eq!(
            w.choose(9, Vector3::ZERO, 1, &stock, &[7, -1]),
            Some([5, -1])
        );
        assert_eq!(w.choose(10, Vector3::ZERO, 1, &stock, &[]), None);
        assert_eq!(w.choose(8, Vector3::ZERO, 1, &stock, &[]), Some([2, 50]));
        assert_eq!(w.choose(8, Vector3::ZERO, 1, &[], &[]), Some([2, -1]));
    }
}
