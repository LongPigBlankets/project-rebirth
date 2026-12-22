//! Implicit eight-neighbour terrain outside the indexed valley. Only overrides
//! and visited tiles cost memory. Coordinates are global, including detours.
use crate::navigation::Graph;
use std::cmp::Reverse;
use std::collections::{BinaryHeap, HashMap, HashSet};
use std::sync::{Arc, OnceLock};
pub type Tile = (i32, i32);
const ROW: usize = 1001 * 4;
// One header row followed by a 10 m grid. The southern border follows the
// mountain mask, including the connected land beyond the old rectangle.
const ROWS: usize = 2262;
// Northwest corner in metres from camp, as in world_extent.gd.
const CORNER: Tile = (-2280, -17680);
const WEST: i32 = CORNER.0 / 2;
const NORTH: i32 = CORNER.1 / 2;
const EAST_END: i32 = WEST + 5000;
const SOUTH_END: i32 = (ROWS as i32 - 2) * 5 + NORTH;

// Same byte layout as world_extent.gd. One immutable copy for the lifetime
// of the extension, regardless of how many maps and snapshots are configured.
static REGION: OnceLock<Arc<[u8]>> = OnceLock::new();

#[derive(Default)]
pub struct Outside {
    terrain: Arc<[u8]>,
    // Height in centimetres, access flags (bit 0 pickup, bit 1 entrance, bit 4 paved), climb id.
    pub trails: HashMap<Tile, (i32, i32, i32)>,
    pub occupied: HashSet<Tile>,
    pub edits: HashMap<Tile, f64>,
    pub walls: HashSet<(Tile, Tile)>,
}

struct Sample {
    offset: usize,
    u: i32,
    v: i32,
}

impl Sample {
    fn at(p: Tile) -> Self {
        let x = p.0 * 2 + 1 - CORNER.0;
        let z = p.1 * 2 + 1 - CORNER.1;
        Self {
            offset: (z as usize / 10 + 1) * ROW + (x as usize / 10) * 4,
            u: x % 10,
            v: z % 10,
        }
    }

    // Keep the factor of 100 until after threshold tests.
    fn blend(&self, get: impl Fn(usize) -> i32) -> i32 {
        let row = |a| (10 - self.u) * get(a) + self.u * get(a + 4);
        (10 - self.v) * row(self.offset) + self.v * row(self.offset + ROW)
    }
}

fn short(buf: &[u8], i: usize) -> i32 {
    i32::from(u16::from_le_bytes([buf[i], buf[i + 1]]))
}

impl Outside {
    pub fn with_field(bytes: &[u8]) -> Option<Self> {
        if bytes.len() != ROWS * ROW {
            return None;
        }
        let terrain = REGION.get_or_init(|| Arc::from(bytes)).clone();
        Some(Self {
            terrain,
            ..Self::default()
        })
    }

    fn land(&self, (i, j): Tile) -> bool {
        if !(WEST..EAST_END).contains(&i)
            || !(NORTH..SOUTH_END).contains(&j)
            || self.occupied.contains(&(i, j))
        {
            return false;
        }
        let t = Sample::at((i, j));
        let field = &self.terrain;
        if j < NORTH + 800 {
            let x = t.offset % ROW;
            let shore = (10 - t.u) * short(field, x) + t.u * short(field, x + 4);
            if (2 * j - CORNER.1) * 320 < shore {
                return false;
            }
        }
        if self.trails.contains_key(&(i, j)) {
            return true;
        }
        let rock = t.blend(|a| i32::from(field[a + 3]));
        rock <= 12850 && (rock < 6400 || t.blend(|a| i32::from(field[a + 2])) >= 12900)
    }

    fn level(&self, p: Tile) -> f64 {
        if let Some(h) = self.edits.get(&p) {
            return *h;
        }
        if let Some(&(cm, _, _)) = self.trails.get(&p) {
            return f64::from(cm) * 0.01;
        }
        if !(WEST..EAST_END).contains(&p.0) || !(NORTH..SOUTH_END).contains(&p.1) {
            return 0.;
        }
        f64::from(Sample::at(p).blend(|a| short(&self.terrain, a))) / 10000. - 16.
    }
}
impl Graph {
    pub fn walk_cell(&self, p: Tile) -> bool {
        if let Some(i) = self.id(p.0, p.1) {
            return self.solid[i] == 0;
        }
        self.outside.as_ref().is_some_and(|o| o.land(p))
    }
    pub fn level(&self, p: Tile) -> f64 {
        if let Some(i) = self.id(p.0, p.1) {
            return f64::from(self.heights[i]);
        }
        self.outside.as_ref().map_or(0., |o| o.level(p))
    }
    fn trail(&self, p: Tile) -> Option<&(i32, i32, i32)> {
        self.outside.as_ref()?.trails.get(&p)
    }
    // High bits of the shared terrain flags identify narrow sections.
    // Passing bays and ordinary roads have no exclusive section.
    pub fn single_track(&self, p: Tile) -> i32 {
        if self.id(p.0, p.1).is_some() {
            return 0;
        }
        self.trail(p).map_or(0, |t| t.1 >> 16)
    }
    pub fn allows(&self, p: Tile, access: u8) -> bool {
        access == 0
            || self.id(p.0, p.1).is_some()
            || self.trail(p).is_none_or(|&(_, flags, _)| {
                (access == 1 && flags & 1 != 0) || (access == 2 && flags & 16 != 0)
            })
    }
    pub fn walk_edge(&self, a: Tile, b: Tile) -> bool {
        if let (Some(i), Some(j)) = (self.id(a.0, a.1), self.id(b.0, b.1)) {
            return self.edge(i, j);
        }
        let Some(o) = self.outside.as_ref() else {
            return false;
        };
        let ok = |x: Tile, y: Tile| {
            // No side entry through the cut bank, including diagonal corners.
            let linked = match (self.trail(x), self.trail(y)) {
                (Some((_, flags, _)), None) | (None, Some((_, flags, _))) => flags & 2 != 0,
                _ => true,
            };
            linked
                && !o.walls.contains(&(x.min(y), x.max(y)))
                && (self.level(x) - self.level(y)).abs() <= 0.50001
        };
        if !ok(a, b) {
            return false;
        }
        a.0 == b.0
            || a.1 == b.1
            || [(a.0, b.1), (b.0, a.1)]
                .iter()
                .all(|&c| ok(a, c) && ok(c, b))
    }
    // Integer weighted octile A* bounds the work on long open routes. Reverse
    // when entering the valley so a sealed destination fails locally.
    pub fn long_route(&self, from: Tile, to: Tile, avoid: &[Tile], access: u8) -> Vec<Tile> {
        let reverse = self.id(to.0, to.1).is_some();
        let (a, b) = if reverse { (to, from) } else { (from, to) };
        let climb = self
            .trail(a)
            .zip(self.trail(b))
            .and_then(|(x, y)| (x.2 == y.2).then_some(x.2));
        let open = |p| {
            self.walk_cell(p)
                && self.allows(p, access)
                && !avoid.contains(&p)
                && climb.is_none_or(|id| self.trail(p).is_some_and(|t| t.2 == id))
        };
        if !open(a) || !open(b) {
            return vec![];
        }
        let mut prev = HashMap::new();
        let mut q = BinaryHeap::new();
        prev.insert(a, (0, a));
        q.push(Reverse((0, 0, a)));
        while let Some(Reverse((_, g, p))) = q.pop() {
            if p == b {
                let mut path = vec![p];
                while *path.last().unwrap() != a {
                    path.push(prev[path.last().unwrap()].1);
                }
                if !reverse {
                    path.reverse();
                }
                return path;
            }
            if prev.len() > 180_000 {
                break;
            }
            if g != prev[&p].0 {
                continue;
            }
            for dx in -1..=1 {
                for dz in -1..=1 {
                    let v = (p.0 + dx, p.1 + dz);
                    let diagonal = dx != 0 && dz != 0;
                    let mut ng = g + if diagonal { 14 } else { 10 };
                    // Same soft directional and centring costs as outskirts.gd.
                    if access != 0
                        && let Some(&(_, flags, _)) = self.trail(v)
                        && flags & (16 | (1 << 15)) != 0
                    {
                        let dot = dx * (((flags >> 6) & 3) - 1) + dz * (((flags >> 8) & 3) - 1);
                        let wrong_way = if reverse { dot > 0 } else { dot < 0 };
                        ng += ((flags >> 10) & 31) + if wrong_way { 14 } else { 0 };
                    }
                    if prev.get(&v).is_some_and(|(best, _)| *best <= ng)
                        || !open(v)
                        || (diagonal && (!open((v.0, p.1)) || !open((p.0, v.1))))
                        || !self.walk_edge(p, v)
                    {
                        continue;
                    }
                    let x = (b.0 - v.0).abs();
                    let z = (b.1 - v.1).abs();
                    let estimate = 12 * x.max(z) + 5 * x.min(z);
                    prev.insert(v, (ng, p));
                    q.push(Reverse((ng + estimate, ng, v)));
                }
            }
        }
        vec![]
    }
}
#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn crossing_and_detours() {
        let mut g = Graph::build(5, [-2, -2], [2., 2.], &[0; 25], &[0.; 25], &[]).unwrap();
        assert!(!g.walk_cell((-3, 0)));
        let mut data = vec![0; ROW * ROWS];
        for tile in data[ROW..].as_chunks_mut::<4>().0 {
            tile.copy_from_slice(&[64, 6, 255, 128]);
        }
        for tile in data[..ROW].as_chunks_mut::<4>().0 {
            tile[..2].copy_from_slice(&(500_u16 * 32).to_le_bytes());
        }
        // An impassable ridge, a river, and a shallow crossing.
        for (p, bank, rock) in [
            ((210, 210), 255, 229),
            ((240, 210), 106, 128),
            ((270, 210), 106, 0),
        ] {
            let a = Sample::at(p).offset;
            for i in [a, a + 4, a + ROW, a + ROW + 4] {
                data[i + 2] = bank;
                data[i + 3] = rock;
            }
        }
        assert!(Outside::with_field(&[]).is_none());
        g.outside = Some(Outside::with_field(&data).unwrap());
        for end in [(WEST + 200, 0), (0, NORTH + 260), (EAST_END - 200, SOUTH_END - 1500)] {
            let path = g.long_route((0, 0), end, &[], 0);
            assert_eq!(path.last(), Some(&end));
            assert!(path.windows(2).all(|w| g.walk_edge(w[0], w[1])));
            assert_eq!(g.long_route(end, (0, 0), &[], 0).first(), Some(&end));
        }
        assert!(
            !g.long_route((0, 0), (-20, 0), &[(-4, 0)], 0)
                .contains(&(-4, 0))
        );
        assert!(!g.walk_cell((210, 210)));
        assert!(!g.walk_cell((240, 210)));
        assert!(g.walk_cell((270, 210)));
        assert!(!g.walk_cell((12, NORTH + 249)));
        assert!(g.walk_cell((12, NORTH + 250)));
        assert!(!g.walk_cell((WEST - 1, 0)));
        assert!(!g.walk_cell((EAST_END, 0)));
        assert!(g.walk_cell((-300, SOUTH_END - 1000)));
        assert!(g.walk_cell((EAST_END - 1, SOUTH_END - 1)));
        assert!(!g.walk_cell((0, SOUTH_END)));
        assert!(!g.walk_cell((0, NORTH - 1)));
    }
}
