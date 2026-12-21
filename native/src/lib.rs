mod actors;
mod dispatch;
mod economy;
mod factory;
mod movement;
mod navigation;
mod outskirts;
mod publication;
mod roster;
mod routing;
mod settlement;
mod view;
mod water;
use godot::prelude::*;
use movement::{Bridge, Frame, Grid, Map, Person, V, WearGrid};
use navigation::Graph;
use routing::{Routes, Status};
use std::sync::Arc;

struct RebirthSimulation;

#[gdextension]
unsafe impl ExtensionLibrary for RebirthSimulation {}

#[derive(GodotClass)]
#[class(init,base=RefCounted)]
struct RebirthNavigation {
    terrain: Option<Arc<Graph>>,
    cache: Routes,
}

#[godot_api]
impl RebirthNavigation {
    #[func]
    fn configure(
        &mut self,
        region: Rect2i,
        cell: Vector2,
        solid: PackedByteArray,
        heights: PackedFloat32Array,
        walls: PackedInt32Array,
        streets: PackedInt32Array,
    ) -> bool {
        let Some(g) = Graph::build(
            region.size.x,
            [region.position.x, region.position.y],
            [cell.x, cell.y],
            solid.as_slice(),
            heights.as_slice(),
            walls.as_slice(),
        ) else {
            return false;
        };
        self.cache = Routes::new(&g, streets.as_slice());
        self.terrain = Some(Arc::new(g));
        true
    }

    #[func]
    fn set_regional_terrain(
        &mut self,
        field: PackedByteArray,
        blocked: PackedInt32Array,
        changes: PackedFloat64Array,
        walls: PackedInt32Array,
    ) -> bool {
        let Some(map) = self.terrain.as_mut().and_then(Arc::get_mut) else {
            return false;
        };
        let Some(mut o) = outskirts::Outside::with_field(field.as_slice()) else {
            return false;
        };
        for &[x, z] in blocked.as_slice().as_chunks::<2>().0 {
            o.occupied.insert((x, z));
        }
        for &[x, z, h] in changes.as_slice().as_chunks::<3>().0 {
            o.edits.insert((x as i32, z as i32), h);
        }
        for &[x, z, u, v] in walls.as_slice().as_chunks::<4>().0 {
            let p = (x, z);
            let q = (u, v);
            o.walls.insert((p.min(q), p.max(q)));
        }
        map.outside = Some(o);
        true
    }

    #[func]
    fn set_mountain_trails(&mut self, tiles: PackedInt32Array) -> bool {
        let Some(o) = self
            .terrain
            .as_mut()
            .and_then(Arc::get_mut)
            .and_then(|m| m.outside.as_mut())
        else {
            return false;
        };
        let (rows, rest) = tiles.as_slice().as_chunks::<5>();
        if !rest.is_empty() {
            return false;
        }
        o.trails = rows
            .iter()
            .map(|&[x, z, h, flags, id]| ((x, z), (h, flags, id)))
            .collect();
        true
    }

    #[func]
    fn world_path(
        &self,
        start: Vector2i,
        end: Vector2i,
        blocked: PackedInt32Array,
        access: u8,
    ) -> PackedInt32Array {
        let Some(map) = &self.terrain else {
            return PackedInt32Array::new();
        };
        let avoid: Vec<_> = blocked
            .as_slice()
            .as_chunks::<2>()
            .0
            .iter()
            .map(|&[x, z]| (x, z))
            .collect();
        let path = map.long_route((start.x, start.y), (end.x, end.y), &avoid, access);
        let cells: Vec<i32> = path.into_iter().flat_map(|(x, z)| [x, z]).collect();
        PackedInt32Array::from(cells.as_slice())
    }

    #[func]
    fn bed_routes(&self, origins: PackedInt32Array, tents: PackedInt32Array) -> PackedInt32Array {
        PackedInt32Array::from(
            routing::bed_routes(self.cache.labels(), origins.as_slice(), tents.as_slice())
                .as_slice(),
        )
    }

    // Workers see only the immutable terrain and private A* scratch data.
    // Preserve request order even when the last worker finishes first.
    #[func]
    fn routes(&mut self, pairs: PackedInt32Array, threshold: i32) -> PackedInt32Array {
        let Some(g) = &self.terrain else {
            return PackedInt32Array::new();
        };
        let (jobs, tail) = pairs.as_slice().as_chunks::<2>();
        if !tail.is_empty() {
            return PackedInt32Array::new();
        }
        PackedInt32Array::from(
            self.cache
                .stage(g, jobs, threshold.max(1) as usize)
                .as_slice(),
        )
    }
    #[func]
    fn discard_routes(&mut self) {
        self.cache.discard();
    }

    #[func]
    fn components(&mut self) -> PackedInt32Array {
        self.terrain
            .as_ref()
            .map(|g| PackedInt32Array::from(self.cache.components(g)))
            .unwrap_or_default()
    }
    #[func]
    fn route(&mut self, start: i32, goal: i32, blocked: PackedInt32Array) -> PackedInt32Array {
        let Some(g) = &self.terrain else {
            return PackedInt32Array::new();
        };
        let (status, cells) = self
            .cache
            .fetch(g, [start, goal], blocked.as_slice().to_vec());
        let mut result = Vec::with_capacity(1 + cells.len());
        result.push(status as i32);
        result.extend_from_slice(cells);
        PackedInt32Array::from(result.as_slice())
    }
    /// Keep the path in the same FIFO as scalar queries and detours. Export
    /// a contiguous travel path, including the return to the starting centre.
    #[func]
    fn trip(&mut self, start: i32, goal: i32, mut at: Vector3, tile_size: f64) -> VarArray {
        let Some(g) = &self.terrain else {
            return VarArray::new();
        };
        let (status, cells) = self.cache.fetch(g, [start, goal], Vec::new());
        let mut length = 0_f64;
        let mut points = PackedVector3Array::new();
        points.resize(cells.len());
        for (dest, &index) in points.as_mut_slice().iter_mut().zip(cells) {
            let x = g.origin[0] + index % g.width;
            let z = g.origin[1] + index / g.width;
            *dest = Vector3::new(
                ((x as f64 + 0.5) * tile_size) as f32,
                0.,
                ((z as f64 + 0.5) * tile_size) as f32,
            );
            // Godot Vector3 uses single precision, script accumulation uses doubles.
            length += at.distance_to(*dest) as f64;
            at = *dest;
        }
        varray![status as i32, length, &points]
    }
    #[func]
    fn align_lanes(
        &self,
        start: Vector3,
        original: PackedVector3Array,
        bridges: PackedFloat64Array,
        decks: PackedInt32Array,
    ) -> PackedVector3Array {
        let Some(g) = &self.terrain else {
            return original;
        };
        let Some(map) = movement_map(g, &bridges, &decks) else {
            return original;
        };
        let mut path = original.as_slice().iter().copied().map(unpack).collect();
        map.align(&mut path, unpack(start), &self.cache.streets);
        path.into_iter().map(pack).collect()
    }
}

fn movement_map<'a>(
    graph: &'a Graph,
    bridges: &PackedFloat64Array,
    tiles: &PackedInt32Array,
) -> Option<Map<'a>> {
    if !bridges.len().is_multiple_of(11) || !tiles.len().is_multiple_of(2) {
        return None;
    }
    let mut map = Map {
        graph,
        bridges: Vec::new(),
        decks: Default::default(),
        single_track_loads: Default::default(),
    };
    for b in bridges.as_slice().as_chunks::<11>().0 {
        map.bridges.push(Bridge {
            vertical: b[0] != 0.,
            centre: b[1],
            foot: b[2],
            run: b[3],
            rise: b[4],
            length: b[5],
            capacity: b[6] as i32,
            load: b[7] as i32,
            origin: [b[8] as i32, b[9] as i32],
            extent: b[10] as i32,
        });
    }
    for pair in tiles.as_slice().as_chunks::<2>().0 {
        if pair[1] as usize >= map.bridges.len() {
            return None;
        }
        map.decks.insert(pair[0] as usize, pair[1] as usize);
    }

    Some(map)
}

#[derive(GodotClass)]
#[class(init,base=RefCounted)]
struct RebirthWorld {
    people: Vec<Person>,
    population: dispatch::Population,
    grid: Grid,
    clock: settlement::Clock,
    roster: roster::Roster,
    crews: roster::Crews,
    factory: factory::Factory,
    water: water::Water,
}

fn unpack(p: Vector3) -> V {
    V(p.x, p.z)
}
fn pack(p: V) -> Vector3 {
    Vector3::new(p.0, 0., p.1)
}

#[godot_api]
impl RebirthWorld {
    /// A change of combat state cancels the unused suffix. Rebase from
    /// the last committed step on the next call, including its exact tail.
    #[func]
    fn drive(&mut self, clock: PackedFloat64Array, fighting: bool) -> PackedFloat64Array {
        let &[elapsed, pending, remainder, delta, minute, ordinary, combat] = clock.as_slice()
        else {
            return PackedFloat64Array::new();
        };
        self.clock = settlement::Clock {
            elapsed,
            pending: pending + delta,
            remainder,
        };
        let c = &mut self.clock;
        let mut result = vec![c.pending];
        for _ in 0..64 {
            let Some(dt) = c.step(if fighting { combat } else { ordinary }, minute) else {
                break;
            };
            result.extend([dt, c.elapsed, c.pending, c.remainder]);
        }
        PackedFloat64Array::from(result.as_slice())
    }

    // Keep clock values as doubles without allocating a per-phase array.
    #[func]
    #[allow(clippy::too_many_arguments)]
    fn actor_actions(
        &mut self,
        phase: i32,
        policy: i32,
        now: f64,
        sleep_duration: f64,
        live: PackedByteArray,
        changes: PackedFloat64Array,
        positions: PackedFloat64Array,
    ) -> PackedInt32Array {
        let actions = self
            .population
            .decide(
                phase,
                policy,
                [now, sleep_duration],
                live.as_slice(),
                changes.as_slice(),
                positions.as_slice(),
            )
            .expect("invalid actor patch");
        PackedInt32Array::from(actions.as_slice())
    }

    #[func]
    fn actions(
        &self,
        phase: i32,
        needs: bool,
        bedtime: bool,
        rows: PackedInt32Array,
    ) -> PackedInt32Array {
        PackedInt32Array::from(dispatch::plan(phase, needs, bedtime, rows.as_slice()).as_slice())
    }

    #[func]
    fn sleep_requests(
        &self,
        ops: PackedInt32Array,
        start: i32,
        retry: bool,
        minimum: i32,
    ) -> PackedInt32Array {
        PackedInt32Array::from(
            dispatch::sleep_requests(
                ops.as_slice(),
                start as usize,
                retry,
                minimum.max(1) as usize,
            )
            .as_slice(),
        )
    }

    #[func]
    fn crew_changes(
        &mut self,
        size: i32,
        reset: bool,
        edits: PackedInt64Array,
    ) -> PackedInt64Array {
        let result = self
            .crews
            .update(size as usize, reset, edits.as_slice())
            .expect("invalid crew assignment");
        PackedInt64Array::from(result.as_slice())
    }

    #[func]
    fn publish_routes(
        &self,
        previous: Option<Gd<view::RebirthViewFrame>>,
        keys: PackedInt64Array,
        changes: PackedFloat64Array,
        activities: PackedStringArray,
        sites: VarArray,
        progress_ids: PackedInt64Array,
    ) -> Gd<view::RebirthViewFrame> {
        view::RebirthViewFrame::publish(
            &self.population,
            &self.people,
            &self.factory,
            previous,
            keys.as_slice(),
            changes.as_slice(),
            activities.as_slice(),
            sites,
            progress_ids.as_slice(),
        )
    }

    #[func]
    fn publish_work(
        &self,
        previous: Option<Gd<publication::RebirthWorkFrame>>,
        count: i32,
        edits: VarDictionary,
    ) -> Gd<publication::RebirthWorkFrame> {
        publication::RebirthWorkFrame::publish(previous, count, edits)
    }

    #[func]
    fn publish_person_changes(&self, rows: VarArray, masks: PackedInt32Array) {
        publication::people(rows, masks.as_slice());
    }
    #[func]
    fn publish_building_changes(&self, rows: VarArray) {
        publication::buildings(rows);
    }
    #[func]
    fn publish_staff(&mut self, count: i32, edits: PackedInt64Array) -> PackedInt64Array {
        PackedInt64Array::from(
            self.roster
                .publish(count.max(0) as usize, edits.as_slice())
                .as_slice(),
        )
    }

    #[func]
    fn job_claims(&self, entries: PackedInt64Array) -> PackedInt64Array {
        PackedInt64Array::from(roster::claims(entries.as_slice()).as_slice())
    }

    #[func]
    fn occupancy(&self, points: PackedVector3Array, size: f32) -> PackedInt32Array {
        PackedInt32Array::from(roster::occupancy(points.as_slice(), size).as_slice())
    }

    #[func]
    fn vitals(
        &mut self,
        dt: f64,
        due: bool,
        effort: PackedFloat64Array,
        flags: PackedByteArray,
        updates: PackedFloat64Array,
    ) -> PackedFloat64Array {
        let frame = self.population.advance(
            dt,
            due,
            effort.as_slice(),
            flags.as_slice(),
            updates.as_slice(),
        );
        PackedFloat64Array::from(frame.as_slice())
    }
    #[func]
    fn wellbeing(&self, days: f64, step: f64, values: PackedFloat64Array) -> PackedFloat64Array {
        PackedFloat64Array::from(settlement::wellbeing(days, step, values.as_slice()).as_slice())
    }

    #[func]
    fn discover(
        &self,
        positions: PackedVector3Array,
        eligible: PackedInt32Array,
        sites: PackedVector3Array,
        rules: PackedFloat64Array,
    ) -> PackedInt32Array {
        PackedInt32Array::from(
            settlement::discover(
                positions.as_slice(),
                eligible.as_slice(),
                sites.as_slice(),
                rules.as_slice(),
            )
            .as_slice(),
        )
    }
    #[func]
    fn index_water(&mut self, centers: PackedVector3Array, sources: PackedInt64Array) -> bool {
        self.water.reset(centers.as_slice(), sources.as_slice())
    }

    #[func]
    fn choose_water(
        &mut self,
        actor: i64,
        from: Vector3,
        region: i64,
        balances: PackedInt64Array,
        changes: PackedInt64Array,
    ) -> PackedInt64Array {
        self.water
            .choose(actor, from, region, balances.as_slice(), changes.as_slice())
            .map(|row| PackedInt64Array::from(row.as_slice()))
            .unwrap_or_default()
    }

    #[func]
    fn reserve_banks(
        &self,
        people: PackedVector3Array,
        groups: PackedInt32Array,
        banks: PackedVector3Array,
        components: PackedInt32Array,
    ) -> PackedInt32Array {
        PackedInt32Array::from(
            settlement::reserve_banks(
                people.as_slice(),
                groups.as_slice(),
                banks.as_slice(),
                components.as_slice(),
            )
            .as_slice(),
        )
    }
    #[func]
    fn targets(&self, people: PackedVector3Array, enemies: PackedVector3Array) -> PackedInt32Array {
        PackedInt32Array::from(
            settlement::targets(people.as_slice(), enemies.as_slice()).as_slice(),
        )
    }
    #[func]
    fn cooldowns(&self, dt: f64, rows: PackedFloat64Array) -> PackedFloat64Array {
        PackedFloat64Array::from(settlement::cooldowns(dt, rows.as_slice()).as_slice())
    }
    #[func]
    fn hits(&self, health: PackedFloat64Array, strikes: PackedFloat64Array) -> PackedFloat64Array {
        PackedFloat64Array::from(settlement::hits(health.as_slice(), strikes.as_slice()).as_slice())
    }
    #[func]
    fn practice(&self, positions: PackedVector3Array, jobs: PackedInt32Array) -> PackedInt32Array {
        PackedInt32Array::from(economy::practice(positions.as_slice(), jobs.as_slice()).as_slice())
    }
    #[func]
    fn recipe_eligibility(
        &mut self,
        kind: GString,
        recipe: GString,
        rules: PackedFloat64Array,
    ) -> i32 {
        self.factory
            .eligibility((kind.to_string(), recipe.to_string()), rules.as_slice())
            .expect("malformed recipe rules")
    }
    #[func]
    fn register_recipe(
        &mut self,
        header: PackedFloat64Array,
        materials: PackedFloat64Array,
        needs: PackedFloat64Array,
        outputs: PackedFloat64Array,
        labour: PackedFloat64Array,
    ) -> i32 {
        self.factory.register(
            header.as_slice(),
            materials.as_slice(),
            needs.as_slice(),
            outputs.as_slice(),
            labour.as_slice(),
        )
    }
    #[func]
    fn advance_sites(
        &mut self,
        dt: f64,
        sites: PackedInt64Array,
        stock: PackedFloat64Array,
        orders: PackedFloat64Array,
        retired: PackedInt64Array,
    ) -> PackedFloat64Array {
        let result = self
            .factory
            .advance(
                dt,
                sites.as_slice(),
                stock.as_slice(),
                orders.as_slice(),
                retired.as_slice(),
            )
            .expect("inconsistent production inputs");
        PackedFloat64Array::from(result.as_slice())
    }
    #[func]
    fn matching_vehicles(&self, live: PackedVector3Array) -> bool {
        self.grid
            .matches_motors(&self.people, live.as_slice().iter().copied().map(unpack))
    }

    #[func]
    fn clear_pedestrian_exit(&self, point: Vector3) -> bool {
        self.grid.motor_clear(&self.people, unpack(point))
    }

    // One call per movement step. No live Godot objects are held by the
    // solver. All rerouting uses the navigation instance directly.
    #[func]
    #[allow(clippy::too_many_arguments)]
    fn advance_step(
        &mut self,
        mut nav: Gd<RebirthNavigation>,
        delta: f64,
        parked_speed: f64,
        parked: PackedVector3Array,
        order: PackedInt32Array,
        slots: PackedInt32Array,
        rows: PackedFloat64Array,
        paths: PackedVector3Array,
        bridges: PackedFloat64Array,
        tiles: PackedInt32Array,
        wear: Rect2i,
        profile: bool,
        step: VarArray,
    ) -> VarArray {
        let Some(graph) = nav.bind().terrain.clone() else {
            return VarArray::new();
        };
        if !delta.is_finite() || !(0.0..=60.).contains(&delta) {
            return VarArray::new();
        }
        let Some(map) = movement_map(&graph, &bridges, &tiles) else {
            return VarArray::new();
        };
        if parked
            .as_slice()
            .iter()
            .any(|p| p.y != 0. || !p.is_finite())
        {
            return VarArray::new();
        }
        if slots.len() != order.len() {
            return VarArray::new();
        }
        // A standalone movement call (or a combat slice) has no clock packet.
        // The spatial grid omits stationed workers. The clock covers everyone.
        let status = step
            .get(0)
            .map(|v| v.to::<PackedByteArray>())
            .unwrap_or_default();
        if !step.is_empty()
            && (step.len() != 7 || slots.as_slice().iter().any(|&i| i as usize >= status.len()))
        {
            return VarArray::new();
        }
        let mut effort = vec![0.; status.len()];
        let mut live: Vec<_> = status
            .as_slice()
            .iter()
            .map(|v| (v & 8) | ((v & 4) >> 1))
            .collect();
        let Some(mut people) = actors::assemble(
            &mut self.people,
            order.as_slice(),
            rows.as_slice(),
            paths.as_slice(),
        ) else {
            return VarArray::new();
        };
        if !step.is_empty() {
            self.population
                .0
                .resize_with(status.len(), Default::default);
        }
        // Repairs can change an actor even when their route is empty.
        let initial: Vec<_> = people
            .iter()
            .map(|p| (p.head, p.p, p.retry, p.animation))
            .collect();
        people.extend(
            parked
                .as_slice()
                .iter()
                .map(|&p| Person::parked(unpack(p), parked_speed)),
        );
        let mut frame = Frame::new(
            map,
            people,
            std::mem::take(&mut self.grid),
            WearGrid {
                origin: V(wear.position.x as f32, wear.position.y as f32),
                width: wear.size.x,
                height: wear.size.y,
            },
        );
        frame.repair_overlaps(initial.len());
        let mut nav = nav.bind_mut();
        let mut metrics = [0_i64; 5]; // requests, hits, searches, disconnected, microseconds
        frame.advance(delta, &mut |map, start, goal, access, blocked| {
            let now = profile.then(std::time::Instant::now);
            let (status, path) = map.reroute(&mut nav.cache, start, goal, access, blocked);
            metrics[0] += 1;
            match status {
                Status::Hit => metrics[1] += 1,
                Status::Search => metrics[2] += 1,
                Status::Disconnected => metrics[3] += 1,
                Status::Invalid => {}
            }
            if let Some(t) = now {
                metrics[4] += t.elapsed().as_nanos() as i64;
            }
            path
        });
        metrics[4] /= 1000;
        let mut values = Vec::with_capacity(7 * initial.len());
        let mut vehicles = Vec::new();
        let mut remaining = Array::<PackedVector3Array>::new();
        for (index, (prior_head, position, retry, animation)) in initial.into_iter().enumerate() {
            let s = &frame.people[index];
            let slot = slots.as_slice()[index] as usize;
            if !step.is_empty() {
                effort[slot] = s.up;
                live[slot] |= u8::from(s.head < s.path.len());
            }
            self.population
                .moved(slot, s.p.0, s.p.1, s.animation, s.retry);
            if s.moved && s.driving() {
                vehicles.extend([index as f64, s.fuel, s.driven]);
            }
            if !s.rerouted
                && s.head == prior_head
                && s.p == position
                && s.retry == retry
                && s.animation == animation
                && s.up == 0.
            {
                continue;
            }
            values.extend([
                index as f64,
                s.p.0 as f64,
                s.p.1 as f64,
                s.retry,
                s.animation,
                s.up,
                if s.rerouted {
                    -1.
                } else {
                    (s.head - prior_head) as f64
                },
            ]);
            if s.rerouted {
                let path: PackedVector3Array = s.path[s.head..].iter().copied().map(pack).collect();
                remaining.push(&path);
            }
        }
        self.grid = frame.grid;
        self.people = frame.people;
        for s in &mut self.people {
            if s.head != 0 && s.head == s.path.len() {
                s.path = Default::default();
                s.head = 0;
            }
        }
        let mut timers = PackedFloat64Array::new();
        let mut arrivals = PackedInt32Array::new();
        if !step.is_empty() {
            let edits = step.at(1).to::<PackedFloat64Array>();
            let due = step.at(4).to::<bool>();
            timers = self.vitals(
                delta,
                due,
                PackedFloat64Array::from(effort.as_slice()),
                status,
                edits,
            );
            // A half-hour drain or an interrupt can change the decision inputs
            // before arrival. In those cases plan later with the committed data.
            if step.at(5).to::<bool>() && !due {
                let changes = step.at(2).to::<PackedFloat64Array>();
                let clock = [step.at(3).to::<f64>(), step.at(6).to::<f64>()];
                if let Some(actions) =
                    self.population
                        .decide(1, 1, clock, &live, changes.as_slice(), &[])
                {
                    arrivals = PackedInt32Array::from(actions.as_slice());
                }
            }
        }
        varray![
            &PackedFloat64Array::from(values.as_slice()),
            &remaining,
            &PackedInt32Array::from(frame.wear.as_slice()),
            &PackedInt64Array::from(metrics.as_slice()),
            &PackedFloat64Array::from(vehicles.as_slice()),
            &timers,
            &arrivals
        ]
    }
}
