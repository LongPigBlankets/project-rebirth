//! Implicit eight-neighbour terrain outside the indexed valley. Only overrides
//! and visited tiles cost memory. Coordinates are global, including detours.
use crate::navigation::Graph;
use std::cmp::Reverse;
use std::collections::{BinaryHeap, HashMap, HashSet};
use std::f64::consts::TAU;
pub type Tile = (i32, i32);
#[derive(Default)]
pub struct Outside {
    pub phases: [[f64; 3]; 3],
    pub occupied: HashSet<Tile>,
    pub edits: HashMap<Tile, f64>,
    pub walls: HashSet<(Tile, Tile)>,
}

fn smooth(x: f64) -> f64 {
    let t = x.clamp(0., 1.);
    t * t * (3. - 2. * t)
}
fn shore(z: f64) -> f64 {
    -4500.
        + 90. * (TAU * z / 4800.).sin()
        + 35. * (TAU * z / 1650.).sin()
        + 15. * (TAU * z / 460.).sin()
}
fn width(s: f64, p: [f64; 3]) -> f64 {
    125. + 46. * (TAU * s / 1720. + p[0]).sin()
        + 21. * (TAU * s / 673. + p[1]).sin()
        + 8. * (TAU * s / 229. + p[2]).sin()
}
impl Outside {
    fn land(&self, (i, j): Tile) -> bool {
        if !(-2500..2500).contains(&i)
            || !(-5000..5000).contains(&j)
            || self.occupied.contains(&(i, j))
        {
            return false;
        }
        let (x, z) = ((2 * i + 1) as f64, (2 * j + 1) as f64);
        (i >= -2178 || x >= shore(z) + 1.)
            && (j >= -4900 || 10000. + z >= width(x, self.phases[0]))
            && (i < 2400 || 5000. - x >= width(z, self.phases[1]))
            && (j < 4900 || 10000. - z >= width(x, self.phases[2]))
    }
    fn level(&self, p: Tile) -> f64 {
        if let Some(h) = self.edits.get(&p) {
            return *h;
        }
        let (x, z) = ((2 * p.0 + 1) as f64, (2 * p.1 + 1) as f64);
        let edge = (-540. - x).max(x - 468.).max(-300. - z).max(z - 708.);
        if edge <= 0. {
            return 0.;
        }
        let plain = 10.
            + 4. * (x * 0.007 + z * 0.003).sin()
            + 3. * (z * 0.009 - x * 0.004).cos()
            + 1.5 * (x * 0.021 - z * 0.012).sin();
        let d = x - shore(z);
        let beach = -0.15 + (d * 0.093).clamp(-12., 2.5);
        beach + (plain * smooth(edge / 280.) - beach) * smooth((d - 20.) / 240.)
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
    pub fn walk_edge(&self, a: Tile, b: Tile) -> bool {
        if let (Some(i), Some(j)) = (self.id(a.0, a.1), self.id(b.0, b.1)) {
            return self.edge(i, j);
        }
        let Some(o) = self.outside.as_ref() else {
            return false;
        };
        let ok = |x: Tile, y: Tile| {
            !o.walls.contains(&(x.min(y), x.max(y)))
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
    pub fn long_route(&self, from: Tile, to: Tile, avoid: &[Tile]) -> Vec<Tile> {
        let reverse = self.id(to.0, to.1).is_some();
        let (a, b) = if reverse { (to, from) } else { (from, to) };
        let open = |p| self.walk_cell(p) && !avoid.contains(&p);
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
                    let ng = g + if diagonal { 14 } else { 10 };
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
        g.outside = Some(Outside::default());
        for end in [(-2200, 0), (0, -4800), (2300, 4800)] {
            let path = g.long_route((0, 0), end, &[]);
            assert_eq!(path.last(), Some(&end));
            assert!(path.windows(2).all(|w| g.walk_edge(w[0], w[1])));
            assert_eq!(g.long_route(end, (0, 0), &[]).first(), Some(&end));
        }
        assert!(
            !g.long_route((0, 0), (-20, 0), &[(-4, 0)])
                .contains(&(-4, 0))
        );
        assert!(!g.walk_cell((-2499, 0)));
        assert!(!g.walk_cell((2499, 0)));
    }
}
