//! Indexed A* adapted from routing-lab/solver.rs. The heap tie rules follow
//! Godot's AStar2D, including selection of the right child for equal keys.
use std::collections::HashSet;

struct Edge {
    to: u32,
    a: i32,
    b: i32,
    cost: f32,
}
pub struct Graph {
    pub outside: Option<crate::outskirts::Outside>,
    pub width: i32,
    pub origin: [i32; 2],
    cell: [f32; 2],
    pub solid: Vec<u8>,
    pub heights: Vec<f32>,
    offsets: Vec<usize>,
    edges: Vec<Edge>,
}

impl Graph {
    pub fn id(&self, x: i32, z: i32) -> Option<usize> {
        let x = x.checked_sub(self.origin[0])?;
        let z = z.checked_sub(self.origin[1])?;
        if !(0..self.width).contains(&x)
            || z < 0
            || z as usize >= self.solid.len() / self.width as usize
        {
            return None;
        }
        Some((z * self.width + x) as usize)
    }
    pub fn edge(&self, i: usize, j: usize) -> bool {
        i == j
            || self.edges[self.offsets[i]..self.offsets[i + 1]]
                .iter()
                .any(|e| e.to as usize == j)
    }
    pub fn build(
        width: i32,
        origin: [i32; 2],
        cell: [f32; 2],
        solid: &[u8],
        heights: &[f32],
        walls: &[i32],
    ) -> Option<Self> {
        let n = solid.len();
        if n == 0
            || n > i32::MAX as usize
            || width <= 0
            || !n.is_multiple_of(width as usize)
            || n != heights.len()
            || !walls.len().is_multiple_of(2)
        {
            return None;
        }
        let wall_set: HashSet<(i32, i32)> = walls
            .as_chunks::<2>()
            .0
            .iter()
            .map(|e| (e[0].min(e[1]), e[0].max(e[1])))
            .collect();
        let allowed = |i: i32, j: i32| {
            (heights[i as usize] as f64 - heights[j as usize] as f64).abs() <= 0.50001
                && !wall_set.contains(&(i.min(j), i.max(j)))
        };
        let mut edges = Vec::with_capacity(n * 8);
        let mut offsets = Vec::with_capacity(n + 1);
        let diagonal = (cell[0] * cell[0] + cell[1] * cell[1]).sqrt();
        for i in 0..n as i32 {
            offsets.push(edges.len());
            let (x, y) = (i % width, i / width);
            // Incoming connections in row-major order, then the four
            // outgoing edges in TerrainNavigation.configure order.
            for (dx, dy) in [
                (-1, -1),
                (0, -1),
                (1, -1),
                (-1, 0),
                (1, 0),
                (0, 1),
                (1, 1),
                (-1, 1),
            ] {
                if !(0..width).contains(&(x + dx)) || !(0..n as i32 / width).contains(&(y + dy)) {
                    continue;
                }
                let j = i + dx + dy * width;
                if !allowed(i, j) {
                    continue;
                }
                let (a, b, cost) = if dx != 0 && dy != 0 {
                    let a = i + dx;
                    let b = i + dy * width;
                    if !allowed(i, a) || !allowed(i, b) || !allowed(a, j) || !allowed(b, j) {
                        continue;
                    }
                    (a, b, diagonal)
                } else {
                    (-1, -1, if dx == 0 { cell[1] } else { cell[0] })
                };
                let climbs = heights[j as usize] as f64 > heights[i as usize] as f64 + 0.00001;
                edges.push(Edge {
                    to: j as u32,
                    a,
                    b,
                    cost: if climbs { cost * 2. } else { cost },
                });
            }
        }
        offsets.push(edges.len());
        Some(Self {
            outside: None,
            width,
            origin,
            cell,
            solid: solid.to_vec(),
            heights: heights.to_vec(),
            edges,
            offsets,
        })
    }

    pub fn components(&self) -> Vec<i32> {
        let mut labels = vec![0; self.solid.len()];
        let mut stack = Vec::new();
        for i in 0..labels.len() {
            if self.solid[i] != 0 || labels[i] != 0 {
                continue;
            }
            labels[i] = i as i32 + 1;
            stack.push(i);
            while let Some(cur) = stack.pop() {
                for e in &self.edges[self.offsets[cur]..self.offsets[cur + 1]] {
                    let j = e.to as usize;
                    if self.solid[j] != 0
                        || labels[j] != 0
                        || (e.a >= 0
                            && (self.solid[e.a as usize] != 0 || self.solid[e.b as usize] != 0))
                    {
                        continue;
                    }
                    labels[j] = labels[i];
                    stack.push(j);
                }
            }
        }
        labels
    }
}
#[derive(Clone, Copy, Default)]
struct Node {
    stamp: i32,
    slot: u32,
    parent: i32,
    g: f32,
    f: f32,
}
pub struct Search {
    solid: Vec<u8>,
    nodes: Vec<Node>,
    heap: Vec<usize>,
    stamp: i32,
}
impl Search {
    pub fn new(graph: &Graph) -> Self {
        let n = graph.solid.len();
        Self {
            solid: graph.solid.clone(),
            nodes: vec![Node::default(); n],
            heap: Vec::with_capacity(n),
            stamp: 0,
        }
    }
    #[inline]
    fn worse(&self, a: usize, b: usize) -> bool {
        let (x, y) = (&self.nodes[a], &self.nodes[b]);
        x.f > y.f || (x.f == y.f && x.g < y.g)
    }
    #[inline]
    fn place(&mut self, pos: usize, id: usize) {
        self.heap[pos] = id;
        self.nodes[id].slot = pos as u32;
    }
    fn rise(&mut self, mut pos: usize, id: usize) {
        while pos > 0 {
            let p = (pos - 1) / 2;
            if !self.worse(self.heap[p], id) {
                break;
            }
            self.place(pos, self.heap[p]);
            pos = p;
        }
        self.place(pos, id);
    }
    fn pop(&mut self) {
        let last = self.heap.pop().unwrap();
        let n = self.heap.len();
        if n == 0 {
            return;
        }
        let mut pos = 0;
        while 2 * pos + 1 < n {
            let mut c = 2 * pos + 1;
            if c + 1 < n && !self.worse(self.heap[c + 1], self.heap[c]) {
                c += 1;
            }
            self.place(pos, self.heap[c]);
            pos = c;
        }
        self.rise(pos, last);
    }
    pub fn solve(&mut self, graph: &Graph, start: usize, goal: usize, blocks: &[i32]) -> Vec<i32> {
        let mut path = Vec::new();
        if start >= self.solid.len()
            || goal >= self.solid.len()
            || blocks.iter().any(|&i| i as usize >= self.solid.len())
        {
            return path;
        }
        if self.stamp == i32::MAX {
            self.nodes.fill(Node::default());
            self.stamp = 0;
        }
        for &i in blocks {
            self.solid[i as usize] = 1;
        }
        self.stamp += 1;
        self.heap.clear();
        let w = graph.width;
        let (gx, gy) = (goal as i32 % w, goal as i32 / w);
        let h = |i: usize| {
            let x = (i as i32 % w - gx) as f32 * graph.cell[0];
            let y = (i as i32 / w - gy) as f32 * graph.cell[1];
            (x * x + y * y).sqrt()
        };
        if self.solid[start] == 0 && self.solid[goal] == 0 {
            self.nodes[start] = Node {
                stamp: self.stamp,
                slot: 0,
                parent: -1,
                g: 0.,
                f: h(start),
            };
            self.heap.push(start);
        }
        while let Some(&cur) = self.heap.first() {
            if cur == goal {
                let mut i = cur as i32;
                while i >= 0 {
                    path.push(i);
                    i = self.nodes[i as usize].parent;
                }
                path.reverse();
                break;
            }
            self.pop();
            self.nodes[cur].stamp = -self.stamp;
            for e in &graph.edges[graph.offsets[cur]..graph.offsets[cur + 1]] {
                let to = e.to as usize;
                let v = self.nodes[to];
                if self.solid[to] != 0 || v.stamp == -self.stamp {
                    continue;
                }
                if e.a >= 0 && (self.solid[e.a as usize] != 0 || self.solid[e.b as usize] != 0) {
                    continue;
                }
                let g = self.nodes[cur].g + e.cost;
                if v.stamp == self.stamp && g >= v.g {
                    continue;
                }
                let slot = if v.stamp == self.stamp {
                    v.slot as usize
                } else {
                    self.heap.push(to);
                    self.heap.len() - 1
                };
                self.nodes[to] = Node {
                    stamp: self.stamp,
                    slot: slot as u32,
                    parent: cur as i32,
                    g,
                    f: g + h(to),
                };
                self.rise(slot, to);
            }
        }
        for &i in blocks {
            self.solid[i as usize] = graph.solid[i as usize];
        }
        path
    }
}

/// Reuse search arenas across waves. Bound the pool's memory on large maps.
pub fn batch(
    graph: &Graph,
    workers: &mut Vec<Search>,
    pairs: &[[i32; 2]],
    threshold: usize,
) -> Vec<Vec<i32>> {
    if pairs.is_empty() {
        return vec![];
    }
    let cpus = std::thread::available_parallelism().map_or(1, usize::from);
    let bytes_per_arena = graph.solid.len().max(1) * (std::mem::size_of::<Node>() + 9);
    let memory_limit = (128 * 1024 * 1024 / bytes_per_arena).max(1);
    let count = if pairs.len() < threshold {
        1
    } else {
        cpus.min(memory_limit).min(8).min(pairs.len().div_ceil(16))
    };
    while workers.len() < count {
        workers.push(Search::new(graph))
    }
    let solve = |search: &mut Search, chunk: &[[i32; 2]]| -> Vec<Vec<i32>> {
        chunk
            .iter()
            .map(|[a, b]| search.solve(graph, *a as usize, *b as usize, &[]))
            .collect()
    };
    if count == 1 {
        return solve(&mut workers[0], pairs);
    }
    std::thread::scope(|scope| {
        let jobs: Vec<_> = workers
            .iter_mut()
            .zip(pairs.chunks(pairs.len().div_ceil(count)))
            .map(|(worker, chunk)| scope.spawn(move || solve(worker, chunk)))
            .collect();
        jobs.into_iter()
            .flat_map(|j| j.join().expect("route worker failed"))
            .collect()
    })
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn occupancy_and_corner_rules() {
        let g = Graph::build(3, [-1, -1], [2.; 2], &[0; 9], &[0.; 9], &[]).unwrap();
        let mut s = Search::new(&g);
        assert_eq!(s.solve(&g, 0, 8, &[]), [0, 4, 8]);
        assert!(s.solve(&g, 0, 8, &[1, 3]).is_empty());
        assert_eq!(s.solve(&g, 0, 8, &[]), [0, 4, 8]);
        assert_eq!(g.id(0, 0), Some(4));
        assert_eq!(g.id(-2, 0), None);
        assert!(s.solve(&g, 0, 8, &[-1]).is_empty());
    }
    #[test]
    fn batch_preserves_scalar_order_and_cost_ties() {
        let mut solid = [0; 1024];
        solid[86] = 1;
        let g = Graph::build(32, [-9, 3], [2.; 2], &solid, &[0.; 1024], &[11, 12]).unwrap();
        let mut scalar = Search::new(&g);
        let mut pairs: Vec<[i32; 2]> = (0..193).map(|i| [i, 1023 - i]).collect();
        pairs.extend([[30, 30], [3, 54], [3, 54], [-1, 3], [1, 1024]]);
        let expected: Vec<_> = pairs
            .iter()
            .map(|&[a, b]| scalar.solve(&g, a as usize, b as usize, &[]))
            .collect();
        let mut workers = vec![];
        for threshold in [usize::MAX, 1, 32, usize::MAX] {
            assert_eq!(batch(&g, &mut workers, &pairs, threshold), expected);
        }
    }
    #[test]
    fn wall_and_cliff_components() {
        let g = Graph::build(4, [0, 0], [2.; 2], &[0; 4], &[0., 0.5, 0.5, 2.], &[1, 2]).unwrap();
        assert_eq!(g.components(), [1, 1, 3, 4]);
        assert_eq!(g.edges[0].cost, 4.);
        assert_eq!(g.edges[1].cost, 2.);
    }
}
