//! Ordered movement adapted from movement-lab/movement.rs. Positions use
//! Godot real_t precision, but timers, fuel and accumulated distances are f64.
use crate::navigation::Graph;
use crate::routing::{Routes, Status};
use std::{
    collections::HashMap,
    ops::{Add, Div, Mul, Sub},
};
#[derive(Copy, Clone, Debug, Default, PartialEq)]
pub struct V(pub f32, pub f32);
impl Add for V {
    type Output = V;
    fn add(self, b: V) -> V {
        V(self.0 + b.0, self.1 + b.1)
    }
}
impl Sub for V {
    type Output = V;
    fn sub(self, b: V) -> V {
        V(self.0 - b.0, self.1 - b.1)
    }
}
impl Mul<f32> for V {
    type Output = V;
    fn mul(self, b: f32) -> V {
        V(self.0 * b, self.1 * b)
    }
}
impl Div<f32> for V {
    type Output = V;
    fn div(self, b: f32) -> V {
        V(self.0 / b, self.1 / b)
    }
}
impl V {
    fn dot(self, b: V) -> f32 {
        self.0 * b.0 + self.1 * b.1
    }
    fn sq(self) -> f32 {
        self.dot(self)
    }
    fn len(self) -> f32 {
        self.sq().sqrt()
    }
    fn normal(self) -> V {
        let l = self.len();
        if l > 0. { self / l } else { V::default() }
    }
    fn tile(self) -> (i32, i32) {
        ((self.0 * 0.5).floor() as i32, (self.1 * 0.5).floor() as i32)
    }
    fn cell(self) -> (i32, i32) {
        (
            (self.0 * 0.25).floor() as i32,
            (self.1 * 0.25).floor() as i32,
        )
    }
    fn lerp(self, b: V, t: f32) -> V {
        self + (b - self) * t
    }
    fn near_line(self, a: V, b: V) -> bool {
        let d = b - a;
        let q = if d.sq() < 1e-20 {
            a
        } else {
            let u = d.dot(self - a) / d.sq();
            if u <= 0. {
                a
            } else if u >= 1. {
                b
            } else {
                a + d * u
            }
        };
        (q - self).sq() < 1.
    }
}

type Cell = (i32, i32);
pub struct WearGrid {
    pub origin: V,
    pub width: i32,
    pub height: i32,
}
pub struct Bridge {
    pub vertical: bool,
    pub origin: [i32; 2],
    pub extent: i32,
    pub centre: f64,
    pub foot: f64,
    pub run: f64,
    pub rise: f64,
    pub length: f64,
    pub capacity: i32,
    pub load: i32,
}
impl Bridge {
    fn height(&self, p: V) -> f64 {
        let offset = ((if self.vertical { p.1 } else { p.0 }) as f64 - self.centre).abs();
        if self.length == 0. {
            return if offset <= self.foot { 0.27 } else { 0. };
        }
        (self.foot - offset).clamp(0., self.run) * self.rise / self.length
    }
}
pub struct Map<'a> {
    pub graph: &'a Graph,
    pub bridges: Vec<Bridge>,
    pub decks: HashMap<usize, usize>,
    pub single_track_loads: HashMap<i32, i32>,
}
impl Map<'_> {
    fn tile(&self, p: V) -> Option<usize> {
        let (x, z) = p.tile();
        self.graph.id(x, z)
    }
    fn walk(&self, p: V) -> bool {
        self.graph.walk_cell(p.tile())
    }
    fn edge(&self, a: V, b: V) -> bool {
        self.graph.walk_edge(a.tile(), b.tile())
    }
    fn deck(&self, p: V) -> Option<usize> {
        self.decks.get(&self.tile(p)?).copied()
    }
    fn admit(&self, s: &Person, b: V) -> bool {
        if s.motor() && s.p.tile() != b.tile() {
            let next = self.graph.single_track(b.tile());
            if next != 0
                && next != self.graph.single_track(s.p.tile())
                && self.single_track_loads.get(&next).is_some_and(|&n| n > 0)
            {
                return false;
            }
        }
        self.deck(b).is_none_or(|j| {
            self.deck(s.p) == Some(j)
                || self.bridges[j].load + s.units() <= self.bridges[j].capacity
        })
    }
    fn section_load(&mut self, at: V, amount: i32) {
        let section = self.graph.single_track(at.tile());
        if section != 0 {
            *self.single_track_loads.entry(section).or_default() += amount;
        }
    }
    fn change_load(&mut self, s: &Person, b: V) {
        if s.motor() && s.p.tile() != b.tile() {
            self.section_load(s.p, -1);
            self.section_load(b, 1);
        }
        let (old, new) = (self.deck(s.p), self.deck(b));
        if old == new {
            return;
        }
        if let Some(i) = old {
            self.bridges[i].load -= s.units();
        }
        if let Some(i) = new {
            self.bridges[i].load += s.units();
        }
    }
    fn segment(&self, a: V, b: V, access: u8) -> bool {
        let n = (((a - b).len() as f64 / 0.2).ceil() as usize).max(1);
        let mut last = a;
        for k in 0..=n {
            let next = a.lerp(b, k as f32 / n as f32);
            if !self.walk(next) || !self.graph.allows(next.tile(), access) || !self.edge(last, next)
            {
                return false;
            }
            last = next;
        }
        true
    }
    fn centre(&self, id: i32) -> V {
        let w = self.graph.width;
        let [x, z] = self.graph.origin;
        V(((x + id % w) * 2 + 1) as f32, ((z + id / w) * 2 + 1) as f32)
    }
    pub fn reroute(
        &self,
        routes: &mut Routes,
        start: V,
        goal: V,
        access: u8,
        blocked: Vec<Cell>,
    ) -> (Status, Vec<V>) {
        let motor = access != 0;
        let Some((a, b)) = self.tile(start).zip(self.tile(goal)) else {
            let path = self
                .graph
                .long_route(start.tile(), goal.tile(), &blocked, access);
            if path.len() < 2 {
                return (Status::Invalid, vec![]);
            }
            let mut points: Vec<V> = path
                .into_iter()
                .map(|(x, z)| V((2 * x + 1) as f32, (2 * z + 1) as f32))
                .collect();
            if self.segment(start, points[1], access) {
                points.remove(0);
            }
            if motor {
                self.align(&mut points, start, &routes.streets);
            }
            return (Status::Search, points);
        };
        let cells = blocked
            .into_iter()
            .filter_map(|(x, z)| self.graph.id(x, z).map(|i| i as i32))
            .collect();
        let (status, path) = routes.fetch(self.graph, [a as i32, b as i32], cells);
        if path.len() < 2 {
            return (status, vec![]);
        }
        let mut points = Vec::with_capacity(path.len());
        if !self.segment(start, self.centre(path[1]), access) {
            points.push(self.centre(path[0]));
        }
        points.extend(path[1..].iter().map(|&i| self.centre(i)));
        if motor {
            self.align(&mut points, start, &routes.streets);
        }
        (status, points)
    }

    // See bridge_layout.gd and street_plan.gd for the flat-grid reference.
    // Only through traffic moves to the lane centre. Turns, blocked adjacent
    // halves of a lane and destinations on the bridge retain their cell.
    pub fn align(&self, path: &mut Vec<V>, start: V, streets: &[[i32; 5]]) {
        let tile = |p: V| {
            let (x, z) = p.tile();
            [x, z]
        };
        let mut i = 0;
        while i < path.len() {
            let Some(deck) = self.deck(path[i]) else {
                i += 1;
                continue;
            };
            let b = &self.bridges[deck];
            let begin = i;
            let first = tile(path[i]);
            while i < path.len() && self.deck(path[i]) == Some(deck) {
                i += 1;
            }
            if i == path.len() {
                break;
            }
            let last = tile(path[i - 1]);
            let axis = usize::from(b.vertical);
            let across = 1 - axis;
            let on = begin == 0 && self.deck(start) == Some(deck);
            if on {
                if last[axis] != b.origin[axis] && last[axis] != b.origin[axis] + b.extent {
                    continue;
                }
            } else if (last[axis] - first[axis]).abs() != b.extent {
                continue;
            }
            if (last[across] - first[across]).abs() > 1 {
                continue;
            }
            let lane = (first[across] - b.origin[across]).div_euclid(2);
            let centre = ((b.origin[across] + 2 * lane + 1) * 2) as f32;
            for p in &mut path[begin..i] {
                if across == 0 {
                    p.0 = centre;
                } else {
                    p.1 = centre;
                }
            }
            if on
                && i > 1
                && tile(start) == first
                && (path[0] - start).dot(path[1] - path[0]) <= 0.00001
                && (start - path[0]).len() <= 1.01
            {
                path.remove(0);
                i -= 1;
            }
        }
        if path.len() < 3 {
            return;
        }
        let mut before = tile(path[0]);
        for i in 1..path.len() - 1 {
            let p = tile(path[i]);
            let after = tile(path[i + 1]);
            if p[1] >= 100 && p[0] < 0 {
                for &[x, z, w, h, a] in streets {
                    if p[0] < x || p[0] >= x + w || p[1] < z || p[1] >= z + h {
                        continue;
                    }
                    let j = a as usize;
                    if before[j] != p[j] || after[j] != p[j] {
                        continue;
                    }
                    let base = [x, z][j];
                    let lane = base + 2 * ((p[j] - base) / 2);
                    let mut neighbour = p;
                    neighbour[j] = lane + 1 - (p[j] - base) % 2;
                    let [nx, nz] = neighbour;
                    if !self
                        .graph
                        .id(nx, nz)
                        .is_some_and(|id| self.graph.solid[id] == 0)
                    {
                        break;
                    }
                    let centre = ((lane + 1) * 2) as f32;
                    if j == 0 {
                        path[i].0 = centre;
                    } else {
                        path[i].1 = centre;
                    }
                    break;
                }
            }
            before = p;
        }
    }
    fn height(&self, a: V) -> f64 {
        let p = a * 0.5 - V(0.5, 0.5);
        let x = p.0.floor();
        let z = p.1.floor();
        let u = (p.0 - x) as f64;
        let v = (p.1 - z) as f64;
        let h = |i, j| self.graph.level((x as i32 + i, z as i32 + j));
        let lo = h(0, 0) + (h(1, 0) - h(0, 0)) * u;
        let hi = h(0, 1) + (h(1, 1) - h(0, 1)) * u;
        lo + (hi - lo) * v
    }
    fn uphill(&self, a: V, b: V) -> bool {
        let d = b - a;
        let probe = a + if d.len() > 0.05 { d.normal() * 0.05 } else { d };
        if let Some(deck) = self.deck(a) {
            return self.bridges[deck].height(probe) > self.bridges[deck].height(a) + 0.000001;
        }
        self.height(probe) > self.height(a) + 0.000001
    }
}

// Godot 4.6 Vector3i::hash, applied to each quarter-metre footprint.
fn roll(x: i32, z: i32, id: u32) -> f64 {
    let mut h: u32 = 0x7f07c65;
    for i in [x as u32, z as u32, id] {
        h ^= i
            .wrapping_mul(0xcc9e2d51)
            .rotate_left(15)
            .wrapping_mul(0x1b873593);
        h = h.rotate_left(13).wrapping_mul(5).wrapping_add(0xe6546b64);
    }
    h = (h ^ (h >> 16)).wrapping_mul(0x85ebca6b);
    h = (h ^ (h >> 13)).wrapping_mul(0xc2b2ae35);
    ((h ^ (h >> 16)) % 1024) as f64 / 1023.
}
fn treads(a: V, b: V, id: u32, grid: &WearGrid, out: &mut Vec<i32>) {
    let n = (((a - b).len() * 4.).ceil() as usize).max(1);
    let across = V(a.1 - b.1, b.0 - a.0).normal();
    let mut last = -1;
    for k in 1..=n {
        let q = a.lerp(b, k as f32 / n as f32);
        let r = roll((q.0 * 4.).floor() as i32, (q.1 * 4.).floor() as i32, id);
        let p = q + across * ((r - 0.5) as f32) * 0.7;
        let x = ((p.0 - grid.origin.0) * 2.).floor() as i32;
        let z = ((p.1 - grid.origin.1) * 2.).floor() as i32;
        let i = z * grid.width + x;
        if (0..grid.width).contains(&x) && (0..grid.height).contains(&z) && i != last {
            out.push(i);
            last = i;
        }
    }
}

// Shared with scripts/native_movement.gd, in the parameters patch.
const INDOORS: u32 = 1 << 0;
const EATING: u32 = 1 << 1;
const DRIVING: u32 = 1 << 2;
const WEAR: u32 = 1 << 3;
const MOTOR: u32 = 1 << 4;
const ENGAGED: u32 = 1 << 5;
const HEAVY: u32 = 1 << 6;

#[derive(Default)]
pub struct Person {
    pub id: u32,
    pub p: V,
    pub speed: f64,
    pub flags: u32,
    pub retry: f64,
    pub animation: f64,
    pub fuel: f64,
    pub driven: f64,
    pub path: std::rc::Rc<[V]>,
    pub head: usize,
    pub up: f64,
    pub moved: bool,
    pub rerouted: bool,
}
impl Person {
    pub fn parked(p: V, speed: f64) -> Self {
        Self {
            p,
            speed,
            flags: DRIVING | MOTOR,
            ..Self::default()
        }
    }
    fn indoors(&self) -> bool {
        self.flags & INDOORS != 0
    }
    fn eating(&self) -> bool {
        self.flags & EATING != 0
    }
    pub fn driving(&self) -> bool {
        self.flags & DRIVING != 0
    }
    fn access(&self) -> u8 {
        if !self.motor() {
            0
        } else if self.flags & HEAVY == 0 {
            1
        } else {
            2
        }
    }
    fn motor(&self) -> bool {
        self.flags & MOTOR != 0
    }
    fn units(&self) -> i32 {
        if self.motor() { 2 } else { 1 }
    }
    pub fn active(&self) -> bool {
        !self.eating() && self.head < self.path.len()
    }
    fn goal(&self) -> V {
        self.path[self.head]
    }
    fn travel(&self, map: &Map, b: V) -> f64 {
        self.speed * if map.uphill(self.p, b) { 0.5 } else { 1. }
    }
}

// Same 4 m broad phase and stable iteration order as the game. A parked
// motor vehicle has no path, but still occupies a bucket and a deck slot.
#[derive(Default)]
pub struct Grid {
    origin: Cell,
    width: usize,
    bins: Vec<Vec<usize>>,
    touched: Vec<usize>,
    outside: HashMap<Cell, Vec<usize>>,
}
impl Grid {
    // A cell spans two terrain tiles. Use a direct lookup on compact maps
    // and retain storage only for occupied cells on large or unbounded maps.
    fn reset(&mut self, g: &Graph) {
        for index in self.touched.drain(..) {
            self.bins[index].clear();
        }
        self.outside.clear();
        let width = g.width as usize / 2 + 1;
        let height = g.solid.len() / g.width as usize / 2 + 1;
        let count = width * height;
        self.origin = (g.origin[0].div_euclid(2), g.origin[1].div_euclid(2));
        self.width = width;
        if count <= 262_144 {
            self.bins.resize_with(count, Vec::new);
        } else {
            self.bins = Vec::new();
        }
    }
    #[inline]
    fn index(&self, cell: Cell) -> Option<usize> {
        let x = cell.0.wrapping_sub(self.origin.0) as usize;
        let z = cell.1.wrapping_sub(self.origin.1) as usize;
        if x >= self.width || z >= self.bins.len() {
            return None;
        }
        let index = z * self.width + x;
        (index < self.bins.len()).then_some(index)
    }
    #[inline]
    fn bucket(&self, cell: Cell) -> Option<&Vec<usize>> {
        if let Some(index) = self.index(cell) {
            Some(&self.bins[index])
        } else if self.outside.is_empty() {
            None
        } else {
            self.outside.get(&cell)
        }
    }
    fn insert(&mut self, cell: Cell, i: usize) {
        if let Some(index) = self.index(cell) {
            let bucket = &mut self.bins[index];
            if bucket.is_empty() {
                self.touched.push(index);
            }
            bucket.push(i);
        } else {
            self.outside.entry(cell).or_default().push(i);
        }
    }

    // Ordinary tent exits can reuse the final motor positions. Verify the
    // live list (including parked vehicles) once before the arrivals pass.
    pub fn matches_motors(&self, people: &[Person], live: impl Iterator<Item = V>) -> bool {
        people
            .iter()
            .filter(|s| !s.indoors() && s.motor())
            .map(|s| s.p)
            .eq(live)
    }
    pub fn motor_clear(&self, people: &[Person], point: V) -> bool {
        !self.occupied(people, point, None, 1.)
    }
    // Overlap and exit checks only need a boolean, not sorted neighbour lists.
    fn occupied(&self, people: &[Person], point: V, actor: Option<usize>, limit_sq: f64) -> bool {
        let motors_only = actor.is_none_or(|i| !people[i].motor());
        let (x, z) = (point - V(1., 1.)).cell();
        let (xx, zz) = (point + V(1., 1.)).cell();
        for y in z..=zz {
            for col in x..=xx {
                if let Some(bucket) = self.bucket((col, y)) {
                    for &j in bucket {
                        let other = &people[j];
                        if actor != Some(j)
                            && (!motors_only || other.motor())
                            && ((point - other.p).sq() as f64) < limit_sq
                        {
                            return true;
                        }
                    }
                }
            }
        }
        false
    }

    fn update(&mut self, i: usize, old: V, new: V) {
        if old.cell() == new.cell() {
            return;
        }
        if let Some(index) = self.index(old.cell()) {
            self.bins[index].retain(|&j| j != i);
        } else if let Some(v) = self.outside.get_mut(&old.cell()) {
            v.retain(|&j| j != i);
        }
        self.insert(new.cell(), i);
    }
    fn near(&self, people: &[Person], i: usize, r: f64) -> Vec<usize> {
        let s = &people[i];
        let d = V(r as f32, r as f32);
        let (x, z) = (s.p - d).cell();
        let (xx, zz) = (s.p + d).cell();
        let mut out = Vec::new();
        for y in z..=zz {
            for col in x..=xx {
                if let Some(bucket) = self.bucket((col, y)) {
                    for &j in bucket {
                        let other = &people[j];
                        if i != j
                            && (s.motor() || other.motor())
                            && (s.p - other.p).sq() as f64 <= r * r
                        {
                            out.push(j);
                        }
                    }
                }
            }
        }
        out.sort_unstable();
        out
    }
}

pub struct Frame<'a> {
    pub map: Map<'a>,
    pub people: Vec<Person>,
    pub vmax: f64,
    pub wear_grid: WearGrid,
    pub wear: Vec<i32>,
    pub grid: Grid,
}
type Detour<'a> = dyn FnMut(&Map<'_>, V, V, u8, Vec<Cell>) -> Vec<V> + 'a;

impl<'a> Frame<'a> {
    pub fn new(mut map: Map<'a>, people: Vec<Person>, mut grid: Grid, wear_grid: WearGrid) -> Self {
        grid.reset(map.graph);
        let mut vmax = 0_f64;
        for (i, s) in people.iter().enumerate() {
            if s.indoors() {
                continue;
            }
            vmax = vmax.max(s.speed);
            if let Some(deck) = map.deck(s.p) {
                map.bridges[deck].load += s.units();
            }
            // Rebuild from vehicle positions, including parked pickups,
            // so no reservations survive a reload or an abandoned trip.
            if s.motor() {
                map.section_load(s.p, 1);
            }
            grid.insert(s.p.cell(), i);
        }
        Self {
            map,
            people,
            vmax,
            wear_grid,
            wear: Vec::new(),
            grid,
        }
    }

    // Legacy saves, teleports and boarding can start a step overlapped.
    // Match the script's ring order and precision. Relocation alone does
    // not count as travel or consume fuel. Parked obstacles never take a turn.
    pub fn repair_overlaps(&mut self, actors: usize) {
        for i in 0..actors {
            let s = &self.people[i];
            let start = s.p;
            if s.indoors()
                || !self
                    .grid
                    .occupied(&self.people, start, Some(i), 0.999 * 0.999)
            {
                continue;
            }
            'rings: for ring in 1..=7 {
                for index in 0..16 {
                    let angle = index as f64 * std::f64::consts::TAU / 16.;
                    let dir = V(angle.cos() as f32, angle.sin() as f32);
                    let point = start + dir * ring as f32 * 1.02;
                    if self.map.walk(point)
                        && self.map.admit(s, point)
                        && !self.grid.occupied(&self.people, point, Some(i), 1.)
                        && self.map.segment(start, point, s.access())
                    {
                        self.map.change_load(s, point);
                        self.grid.update(i, start, point);
                        self.people[i].p = point;
                        break 'rings;
                    }
                }
            }
        }
    }

    fn open_walk(&mut self, i: usize, dt: f64) -> bool {
        let s = &self.people[i];
        if s.driving() || s.indoors() || s.flags & ENGAGED != 0 {
            return false;
        }
        let mut budget = s.speed * dt;
        for j in self
            .grid
            .near(&self.people, i, 1. + (s.speed + self.vmax) * dt)
        {
            let other = &self.people[j];
            if other.head < other.path.len() || (s.p - other.p).len() as f64 <= 1. + budget {
                return false;
            }
        }
        let mut length = 0.;
        let mut at = s.p;
        for &b in &s.path[s.head..] {
            let (x, z) = at.tile();
            let (u, v) = b.tile();
            if self.map.tile(at).is_none()
                || self.map.tile(b).is_none()
                || self.map.deck(at).is_some()
                || self.map.deck(b).is_some()
                || !self.map.walk(b) && self.map.graph.allows(b.tile(), s.access())
                || !self.map.edge(at, b)
                || !self.map.walk(V(at.0, b.1))
                || !self.map.walk(V(b.0, at.1))
                || b != V((u * 2 + 1) as f32, (v * 2 + 1) as f32)
                || (at - b).len() as f64 > 2.83
            {
                return false;
            }
            for y in z.min(v) - 1..=z.max(v) + 1 {
                for col in x.min(u) - 1..=x.max(u) + 1 {
                    if self
                        .map
                        .graph
                        .id(col, y)
                        .is_some_and(|j| self.map.graph.heights[j] != 0.)
                    {
                        return false;
                    }
                }
            }
            length += (at - b).len() as f64;
            if length >= budget {
                break;
            }
            at = b;
        }
        let s = &mut self.people[i];
        let start = s.p;
        while s.active() && budget > 0.000001 {
            let b = s.goal();
            let a = s.p;
            let d = (a - b).len();
            s.p = if d <= budget as f32 || d < 0.00001 {
                b
            } else {
                a + (b - a) / d * budget as f32
            };
            let travelled = (a - s.p).len() as f64;
            s.animation += travelled;
            if travelled > 0. && s.flags & WEAR != 0 {
                treads(a, s.p, s.id, &self.wear_grid, &mut self.wear);
            }
            if d as f64 <= budget + 0.00001 {
                s.head += 1;
            }
            budget -= d as f64;
        }
        s.retry = (s.retry - dt.min(length / s.speed)).max(0.);
        self.grid.update(i, start, s.p);
        true
    }
    pub fn advance(&mut self, mut remaining: f64, detour: &mut Detour<'_>) {
        let mut active = Vec::new();
        for i in 0..self.people.len() {
            if self.people[i].active() && !self.open_walk(i, remaining) {
                active.push(i);
            }
        }
        while remaining > 0.000001 {
            let slice = remaining.min(2.);
            for &i in &active {
                let mut left = slice;
                while left > 0.000001 && self.people[i].active() {
                    let s = &self.people[i];
                    let dist = (s.p - s.goal()).len() as f64;
                    if dist < 0.00001 {
                        self.people[i].head += 1;
                        continue;
                    }
                    let speed = s.travel(&self.map, s.goal());
                    let step = left.min(dist / speed);
                    left -= step;
                    let old = s.p;
                    let count = s.path.len() - s.head;
                    self.travel(i, step, dist, speed, detour);
                    let s = &self.people[i];
                    if old == s.p && count == s.path.len() - s.head {
                        break;
                    }
                }
            }
            remaining -= slice;
        }
    }

    fn travel(&mut self, i: usize, step: f64, dist: f64, speed: f64, detour: &mut Detour<'_>) {
        self.people[i].retry = (self.people[i].retry - step).max(0.);
        let s = &self.people[i];
        let a = s.p;
        let goal = s.goal();
        let budget = (speed * step).min(dist);
        let dir = (goal - a).normal();
        let mut next = if budget >= dist - 0.000001 {
            goal
        } else {
            a + dir * budget as f32
        };
        if !self.map.admit(s, next) {
            return;
        }
        let mut shuffled = false;
        let neighbours = self.grid.near(
            &self.people,
            i,
            (1.25 + (s.speed + self.vmax) * 2.).max(1.5),
        );
        let clear = |b: V| {
            self.map.walk(b)
                && self.map.graph.allows(b.tile(), s.access())
                && self.map.edge(a, b)
                && neighbours.iter().all(|&j| {
                    let o = &self.people[j];
                    (a - o.p).len() as f64 > (1.25 + (s.speed + o.speed) * 2.).max(1.5)
                        || !o.p.near_line(a, b)
                })
        };
        let mut retry = s.retry;
        if !clear(next) {
            if s.head + 1 == s.path.len() && dist < 1.1 {
                self.people[i].head += 1;
                return;
            }
            if retry <= 0. {
                retry = 20.;
                let finish = *s.path.last().unwrap();
                let mut blocked = Vec::new();
                for j in self.grid.near(&self.people, i, 1.25 + s.speed * 120.) {
                    let o = &self.people[j];
                    let tile = o.p.tile();
                    if !o.active()
                        && tile != a.tile()
                        && tile != finish.tile()
                        && self.map.walk(o.p)
                        && !blocked.contains(&tile)
                    {
                        blocked.push(tile);
                    }
                }
                if !blocked.is_empty() {
                    let path = detour(&self.map, a, finish, s.access(), blocked);
                    if !path.is_empty() && path != s.path[s.head..] {
                        let s = &mut self.people[i];
                        s.retry = retry;
                        s.rerouted = true;
                        s.path = path.into();
                        s.head = 0;
                        return;
                    }
                }
            }
            if s.head + 1 < s.path.len()
                && dist < 1.1
                && self.map.segment(a, s.path[s.head + 1], s.access())
            {
                let s = &mut self.people[i];
                s.head += 1;
                s.retry = retry;
                return;
            }
            let side = V(-dir.1, dir.0);
            let mut rep = V::default();
            for j in &neighbours {
                let away = a - self.people[*j].p;
                let gap = away.len();
                if gap > 0.001 && gap < 1.5 {
                    rep = rep + away / gap * ((1.5_f64 - gap as f64) as f32) * 2.
                }
            }
            for h in [
                dir * 0.15 + side,
                dir * 0.15 - side,
                dir * 0.35 + rep,
                dir * (-0.6) + side,
                dir * (-0.6) - side,
            ] {
                if (h.sq() as f64) < 0.001 {
                    continue;
                }
                let mut trial = (s.travel(&self.map, a + h) * step).min(dist);
                if s.driving() {
                    trial = trial.min(budget)
                }
                let b = a + h.normal() * (trial as f32);
                if self.map.admit(s, b) && clear(b) {
                    next = b;
                    shuffled = true;
                    break;
                }
            }
            if !shuffled {
                self.people[i].retry = retry;
                return;
            }
        }
        if !self.map.walk(V(next.0, a.1)) || !self.map.walk(V(a.0, next.1)) {
            self.people[i].retry = retry;
            return;
        }
        let dist = (next - a).len() as f64;
        let up = if self.map.uphill(a, next) {
            step.min(dist / (s.speed * 0.5))
        } else {
            0.
        };

        let s = &mut self.people[i];
        s.retry = retry;
        s.up += up;
        s.animation += dist;
        self.map.change_load(s, next);
        self.grid.update(i, a, next);
        s.p = next;
        s.moved = true;
        if !shuffled && s.flags & WEAR != 0 {
            treads(a, next, s.id, &self.wear_grid, &mut self.wear);
        }
        if s.driving() {
            s.fuel = (s.fuel - dist).max(0.);
            s.driven += dist;
        }
        if (next - goal).len() < 0.00001 {
            s.head += 1;
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn grid_handles_negative_origins_reuse_and_outside_moves() {
        let mut grid = Grid::default();
        let terrain = Graph::build(4, [-3, -3], [2., 2.], &[0; 16], &[0.; 16], &[]).unwrap();
        grid.reset(&terrain);
        assert_eq!(grid.index((-2, -2)), Some(0));
        assert_eq!(grid.index((0, 0)), Some(8));
        assert_eq!(grid.index((1, -2)), None);
        grid.insert((-1, -1), 3);
        grid.update(3, V(-1., -1.), V(50., 0.));
        assert_eq!(grid.bucket((12, 0)).unwrap(), &[3]);
        grid.update(3, V(50., 0.), V(1., 1.));
        assert_eq!(grid.bucket((0, 0)).unwrap(), &[3]);
        grid.reset(&terrain);
        assert!(grid.bucket((0, 0)).unwrap().is_empty());
        assert!(grid.bucket((12, 0)).is_none());
    }

    #[test]
    fn parked_obstacles_and_passive_loads_share_the_repair_grid() {
        let graph = Graph::build(6, [0, 0], [2.; 2], &[0; 36], &[0.; 36], &[]).unwrap();
        let bridge = Bridge {
            vertical: false,
            origin: [1, 1],
            extent: 1,
            centre: 3.,
            foot: 1.,
            run: 0.,
            rise: 0.,
            length: 0.,
            capacity: 4,
            load: 1,
        };
        let map = Map {
            graph: &graph,
            single_track_loads: HashMap::new(),
            bridges: vec![bridge],
            decks: HashMap::from([(7, 0)]),
        };
        let p = V(3., 3.);
        let people = vec![
            Person {
                p,
                speed: 0.06,
                ..Person::default()
            },
            Person {
                p,
                flags: INDOORS | MOTOR,
                ..Person::default()
            },
            Person::parked(p, 0.3),
        ];
        let mut frame = Frame::new(
            map,
            people,
            Grid::default(),
            WearGrid {
                origin: V(0., 0.),
                width: 24,
                height: 24,
            },
        );
        assert_eq!(frame.map.bridges[0].load, 4);
        assert_eq!(frame.vmax, 0.3);
        frame.repair_overlaps(2);
        assert_eq!(frame.people[0].p, V(4.02, 3.));
        assert_eq!(frame.people[1].p, p);
        assert_eq!(frame.people[2].p, p);
        assert_eq!(frame.map.bridges[0].load, 3);
        assert!(frame.wear.is_empty());
        assert!(frame.grid.matches_motors(&frame.people, [p].into_iter()));
        assert!(!frame.grid.motor_clear(&frame.people, p));
        assert!(frame.grid.motor_clear(&frame.people, V(4., 3.)));
        assert_eq!(frame.grid.near(&frame.people, 2, 1.1), vec![0]);
    }

    #[test]
    fn repair_observes_actor_order_across_cell_boundaries() {
        let graph = Graph::build(6, [0, 0], [2.; 2], &[0; 36], &[0.; 36], &[]).unwrap();
        let map = Map {
            graph: &graph,
            single_track_loads: HashMap::new(),
            bridges: vec![],
            decks: HashMap::new(),
        };
        let p = V(3.9, 3.);
        let people = vec![
            Person::parked(p, 0.3),
            Person {
                p,
                ..Person::default()
            },
            Person {
                p,
                ..Person::default()
            },
        ];
        let mut frame = Frame::new(
            map,
            people,
            Grid::default(),
            WearGrid {
                origin: V(0., 0.),
                width: 24,
                height: 24,
            },
        );
        frame.repair_overlaps(3);
        let moved = frame.people[0].p;
        assert_ne!(moved.cell(), p.cell());
        assert!(frame.grid.motor_clear(&frame.people, p));
        assert!(!frame.grid.motor_clear(&frame.people, moved));
        assert_eq!(frame.people[1].p, p);
        assert_eq!(frame.people[2].p, p);
        assert!(!frame.people[0].moved);
    }

    #[test]
    fn crossing_segment_blocks_both_directions() {
        let (a, b) = (V(-1., 0.), V(1., 0.));
        assert!(V(0., 0.5).near_line(a, b));
        assert!(V(0., 0.5).near_line(b, a));
        assert!(!V(0., 1.).near_line(a, b));
        assert!(!V(-3., 0.).near_line(a, b));
    }

    #[test]
    fn wear_tracks_multiple_cells_without_a_fixed_step_limit() {
        let grid = WearGrid {
            origin: V(-10., -10.),
            width: 40,
            height: 40,
        };
        let mut marks = Vec::new();
        treads(V(-1., 0.), V(1., 0.), 123, &grid, &mut marks);
        assert!(marks.len() > 3);
        assert!(marks.windows(2).all(|pair| pair[0] != pair[1]));
        assert!(marks.iter().all(|&i| (0..1600).contains(&i)));
    }
}
