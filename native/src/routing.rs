//! One FIFO per terrain generation. Searches with temporary obstacles and
//! ordinary trips compete for the same slots. Speculation never evicts.
use crate::navigation::{self, Graph, Search};
use std::collections::{HashMap, HashSet, VecDeque};

/// Predict only the endpoints. Each region has its own ordered queue of
/// entrances, but all entrances of one tent draw on the same free beds.
/// A changed claim during live dispatch can only waste a staged search.
pub fn bed_routes(labels: &[i32], origins: &[i32], mut tents: &[i32]) -> Vec<i32> {
    let mut queues = HashMap::<i32, VecDeque<(usize, i32)>>::new();
    let mut free = vec![];
    // Records are [remaining beds, door count, door cell ids...].
    while !tents.is_empty() {
        let &[beds, count, ref rest @ ..] = tents else {
            return vec![];
        };
        let Some((doors, tail)) = rest.split_at_checked(count as usize) else {
            return vec![];
        };
        tents = tail;
        if beds <= 0 {
            continue;
        }
        let slot = free.len();
        free.push(beds);
        for &door in doors {
            if let Some(&region) = labels.get(door as usize).filter(|&&r| r > 0) {
                let queue = queues.entry(region).or_default();
                if queue.back().is_none_or(|&(last, _)| last != slot) {
                    queue.push_back((slot, door));
                }
            }
        }
    }
    let mut seen = HashSet::new();
    let mut pairs = vec![];
    for &origin in origins {
        let Some(queue) = labels.get(origin as usize).and_then(|r| queues.get_mut(r)) else {
            continue;
        };
        while let Some(&(slot, door)) = queue.front() {
            if free[slot] == 0 {
                queue.pop_front();
                continue;
            }
            free[slot] -= 1;
            // Two people sharing a tile still require two beds.
            if seen.insert([origin, door]) {
                pairs.extend([origin, door]);
            }
            break;
        }
    }
    pairs
}

#[derive(Debug, Clone, PartialEq, Eq, Hash)]
struct Key {
    ends: [i32; 2],
    blocked: Vec<i32>,
}

const LIMIT: usize = 4096;
#[derive(Default)]
pub struct Routes {
    search: Option<Search>,
    workers: Vec<Search>,
    fifo: VecDeque<Key>,
    paths: HashMap<Key, Vec<i32>>,
    staged: HashMap<[i32; 2], Vec<i32>>,
    components: Vec<i32>,
    pub streets: Vec<[i32; 5]>,
}

#[derive(Clone, Copy, PartialEq, Debug)]
#[repr(i32)]
pub enum Status {
    Search = 0,
    Hit = 1,
    Disconnected = 2,
    Invalid = 3,
}

impl Routes {
    pub fn new(graph: &Graph, streets: &[i32]) -> Self {
        Self {
            search: Some(Search::new(graph)),
            streets: streets.as_chunks::<5>().0.to_vec(),
            ..Default::default()
        }
    }
    pub fn components(&mut self, graph: &Graph) -> &[i32] {
        if self.components.is_empty() {
            self.components = graph.components();
        }
        &self.components
    }
    pub fn labels(&self) -> &[i32] {
        &self.components
    }
    pub fn discard(&mut self) {
        self.staged.clear();
    }
    pub fn stage(&mut self, g: &Graph, pairs: &[[i32; 2]], threshold: usize) -> Vec<i32> {
        self.discard();
        let mut indices = vec![];
        let mut jobs = vec![];
        for (i, &ends) in pairs.iter().enumerate() {
            if !self.paths.contains_key(&Key {
                ends,
                blocked: vec![],
            }) {
                jobs.push(ends);
                indices.push(i as i32);
            }
        }
        let answers = navigation::batch(g, &mut self.workers, &jobs, threshold);
        self.staged.extend(jobs.into_iter().zip(answers));
        indices
    }
    pub fn fetch(&mut self, g: &Graph, ends: [i32; 2], mut blocked: Vec<i32>) -> (Status, &[i32]) {
        let [a, b] = ends.map(|v| v as usize);
        if [a, b].iter().any(|&i| g.solid.get(i) != Some(&0)) {
            return (Status::Invalid, &[]);
        }
        blocked.retain(|&i| g.solid.get(i as usize) == Some(&0));
        blocked.sort_unstable();
        blocked.dedup();
        if blocked.contains(&ends[0]) || blocked.contains(&ends[1]) {
            return (Status::Invalid, &[]);
        }
        let key = Key { ends, blocked };
        if self.paths.contains_key(&key) {
            return (Status::Hit, &self.paths[&key]);
        }
        if !self.components.is_empty() && self.components[a] != self.components[b] {
            return (Status::Disconnected, &[]);
        }
        let Some(search) = self.search.as_mut() else {
            return (Status::Invalid, &[]);
        };
        let path = if key.blocked.is_empty() {
            self.staged
                .remove(&ends)
                .unwrap_or_else(|| search.solve(g, a, b, &[]))
        } else {
            search.solve(g, a, b, &key.blocked)
        };
        if self.fifo.len() == LIMIT
            && let Some(old) = self.fifo.pop_front()
        {
            self.paths.remove(&old);
        }
        self.fifo.push_back(key.clone());
        (Status::Search, self.paths.entry(key).or_insert(path))
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn first_reachable_door_and_capacity_across_regions() {
        let labels = [0, 1, 1, 1, 2, 2, 2, 3];
        let tents = [3, 4, 0, 2, 3, 5, 1, 1, 6, 1, 1, 3];
        // First tent fills with two people at cell 1 and one at cell 4.
        // Each queue must then skip it. Region 3 has no door.
        assert_eq!(
            bed_routes(&labels, &[7, -1, 1, 1, 4, 4, 1, 1], &tents),
            [1, 2, 4, 5, 4, 6, 1, 3]
        );
        for bad in [&[1][..], &[1, 2, 1], &[1, -1], &[1, 1, 10]] {
            assert!(bed_routes(&labels, &[1], bad).is_empty());
        }
    }

    #[test]
    fn demand_order_wins_over_predicted_beds() {
        let g = Graph::build(8, [0, 0], [2.; 2], &[0; 64], &[0.; 64], &[]).unwrap();
        let mut batched = Routes::new(&g, &[]);
        let mut scalar = Routes::new(&g, &[]);
        for r in [&mut batched, &mut scalar] {
            r.fetch(&g, [0, 63], vec![]);
        }
        assert_eq!(
            batched.stage(&g, &[[0, 63], [1, 62], [2, 63], [3, 62]], 1),
            [1, 2, 3]
        );
        for (ends, blocked) in [
            ([2, 63], vec![]),
            ([3, 62], vec![12]),
            ([1, 57], vec![]),
            ([0, 63], vec![]),
            ([3, 62], vec![]),
        ] {
            assert_eq!(
                batched.fetch(&g, ends, blocked.clone()),
                scalar.fetch(&g, ends, blocked)
            );
        }
        assert_eq!(batched.staged.len(), 1);
        batched.discard();
        assert_eq!(batched.fifo, scalar.fifo);
        assert_eq!(batched.paths, scalar.paths);
    }

    #[test]
    fn same_queue_for_stable_and_temporary_cells() {
        let g = Graph::build(65, [0, 0], [2.; 2], &[0; 4225], &[0.; 4225], &[]).unwrap();
        let mut r = Routes::new(&g, &[]);
        assert_eq!(r.fetch(&g, [0, 66], vec![1, 65]).0, Status::Search);
        assert_eq!(r.fetch(&g, [0, 66], vec![65, 1, 1]), (Status::Hit, &[][..]));
        assert_eq!(r.stage(&g, &[[0, 66]], 32), [0]);
        assert_eq!(r.fifo.len(), 1);
        assert_eq!(r.fetch(&g, [0, 66], vec![]), (Status::Search, &[0, 66][..]));
        for i in 0..4095 {
            r.fetch(&g, [i, i], vec![]);
        }
        assert_eq!(r.fetch(&g, [0, 66], vec![]).0, Status::Hit);
        assert_eq!(r.fetch(&g, [0, 66], vec![1, 65]).0, Status::Search);
        assert_eq!(r.fifo.len(), 4096);
    }
}
