//! Serial production transactions. The material slots are local to a world.
//! A run can consume the preceding run's output in the very same minute.
use crate::economy;
use std::collections::HashMap;
#[derive(Default)]
pub struct Factory {
    recipes: Vec<Recipe>,
    balances: Vec<f64>,
    orders: HashMap<i64, Order>,
    sequence: Vec<i64>,
    gates: HashMap<(String, String), Gate>,
}

// Catalogue facts are stable across sites, but mods and tests can edit
// nested requirements in place. Compare the complete inputs, not just IDs.
struct Gate {
    rules: Vec<f64>,
    status: i32,
}

// Codes match NativeFactory.Gate. A negative code identifies the first
// missing capability. Dynamic research, damage and mode are checked in
// priority order because earlier completions can unlock subsequent work.
fn evaluate(rules: &[f64]) -> Option<i32> {
    let (&[placeholder, duration, products, inspection, capital, energy], checks) =
        rules.split_first_chunk::<6>()?;
    if placeholder != 0. || duration <= 0. || (products == 0. && inspection == 0.) {
        return Some(1);
    }
    if capital != 0. || energy > 0. {
        return Some(2);
    }
    if !checks.len().is_multiple_of(4) {
        return None;
    }
    for &[tag, a, b, c] in checks.as_chunks::<4>().0 {
        match tag as i32 {
            // Capability ordinal (one-based), available, minimum, lining.
            key if key < 0 => {
                if a < b || c != 0. {
                    return Some(key);
                }
            }
            // Labourer, minimum skill, has domain.
            3 => {
                if a == 0. || (b > 0. && c == 0.) {
                    return Some(3);
                }
            }
            4 => {
                if a != 0. {
                    return Some(4);
                }
            }
            5 => {
                if a == 0. {
                    return Some(5);
                }
            }
            _ => return None,
        }
    }
    Some(0)
}

// A patch is the only way the recipe or ordered crew inputs can change.
// Store the selected indices and the exact ordered rate once per patch.
struct Order {
    header: [f64; 10],
    workers: Vec<f64>,
    rate: f64,
    last_block: Option<f64>,
}
impl Order {
    // In the persistent schedule 5+n encodes n unchanged blocked sites.
    // Re-evaluate scarcity every minute, even when skipping the report.
    fn blocked(&mut self, reason: f64, sparse: bool, report: &mut Vec<f64>, skip: &mut usize) {
        if sparse && self.last_block == Some(reason) {
            *skip += 1;
        } else {
            emit_skip(report, skip);
            report.push(reason);
        }
        self.last_block = Some(reason);
    }

    fn prepare(recipe: &Recipe, row: &[f64]) -> Option<Self> {
        let (&header, crew) = row.split_first_chunk::<10>()?;
        let mut workers = Vec::new();
        let mut lead = 0f64;
        let mut total = 0.;
        for (i, worker) in crew.chunks_exact(3 + recipe.minima.len()).enumerate() {
            if let Some(speed) = recipe.worker_rate(worker) {
                lead = lead.max(speed);
                total += speed;
                workers.push(i as f64);
            }
        }
        let rate = if recipe.automated {
            1.
        } else {
            lead + 0.25 * (total - lead)
        };
        Some(Self {
            header,
            workers,
            rate,
            last_block: None,
        })
    }
}

fn emit_skip(report: &mut Vec<f64>, skip: &mut usize) {
    if *skip > 0 {
        report.push(5. + *skip as f64);
        *skip = 0;
    }
}

#[derive(Default)]
struct Recipe {
    duration: f64,
    automated: bool,
    tool: f64,
    remembered: f64,
    learning: f64,
    curve: Vec<[f64; 2]>,
    specialist: i32,
    minima: Vec<f64>,
    materials: Vec<[f64; 4]>, // token, base good, grade, source
    needs: Vec<f64>,
    outputs: Vec<[f64; 3]>, // token, amount, destination
}
const WATER: i32 = 1;
const MOLTEN: i32 = 2;
const INSPECT: i32 = 3;
const STEAM: i32 = 4;
const HOT: i32 = 5;
const GLOBAL: i32 = 0;

// Shared with native_factory.gd. The adapter observes attendance, while
// this recipe owns qualification, rate and worker selection.
const ASSIGNED: i32 = 1;
const PRESENT: i32 = 2;
const SERVICE: i32 = 4;
const EATING: i32 = 8;
const COMBAT: i32 = 16;
const ADA: i32 = 32;
const METALLURGY: i32 = 64;
const EXPERIENCED: i32 = 128;

impl Recipe {
    fn worker_rate(&self, worker: &[f64]) -> Option<f64> {
        let (&[facts, tool, speed], levels) = worker.split_first_chunk::<3>()?;
        let flags = facts as i32;
        let required = ASSIGNED | PRESENT | self.specialist;
        if flags & required != required
            || flags & (SERVICE | EATING | COMBAT) != 0
            || (self.tool > 1. && tool < self.tool)
            || levels
                .iter()
                .zip(&self.minima)
                .any(|(level, min)| level < min)
        {
            return None;
        }
        Some(if flags & EXPERIENCED != 0 {
            speed * 1.1
        } else {
            speed
        })
    }

    fn efficiency(&self, n: f64) -> f64 {
        let Some(&[mut count, mut previous]) = self.curve.first() else {
            return 1.;
        };
        if n <= count {
            return previous;
        }
        for &[next, value] in &self.curve[1..] {
            if n <= next {
                return previous + (value - previous) * ((n - count) / (next - count).max(1.));
            }
            count = next;
            previous = value;
        }
        previous
    }
    fn multiplier(&self, runs: f64, penalty: f64) -> f64 {
        let mut rate = penalty * self.efficiency(runs);
        if self.learning > 0. {
            let base = self.remembered.clamp(0., 1.);
            rate *= base + (1. - base) * (runs / self.learning).clamp(0., 1.);
        }
        rate
    }
}

// Blocked records contain only status. Active records start with
// [status, progress, worker_count, selected indices...]
// Negative statuses encode a missing requirement. 0 waits for workers, 1
// advances, 2 completes, 3 and 4 signal a full steam or hot water buffer.
// A completion adds ordered deductions [slot, qty, from_pipe, balance],
// followed by [output quantity, balance] for each product in recipe order.
impl Factory {
    pub fn progress(&self, key: i64) -> Option<f64> {
        self.orders.get(&key).map(|s| s.header[2])
    }
    pub fn eligibility(&mut self, key: (String, String), rules: &[f64]) -> Option<i32> {
        if let Some(gate) = self.gates.get(&key)
            && gate.rules == rules
        {
            return Some(gate.status);
        }
        let status = evaluate(rules)?;
        self.gates.insert(
            key,
            Gate {
                rules: rules.to_vec(),
                status,
            },
        );
        Some(status)
    }

    pub fn register(
        &mut self,
        header: &[f64],
        materials: &[f64],
        needs: &[f64],
        products: &[f64],
        labour: &[f64],
    ) -> i32 {
        let Some((&specialist, minima)) = labour.split_first() else {
            return -1;
        };
        let specialist = match specialist as i32 {
            0 => 0,
            1 => ADA,
            2 => METALLURGY,
            _ => return -1,
        };
        let Some((&[duration, auto, tool, remembered, learning], curve)) =
            header.split_first_chunk::<5>()
        else {
            return -1;
        };
        if !curve.len().is_multiple_of(2)
            || !materials.len().is_multiple_of(4)
            || !needs.len().is_multiple_of(6)
            || !products.len().is_multiple_of(3)
        {
            return -1;
        }
        let index = self.recipes.len();
        self.recipes.push(Recipe {
            duration,
            specialist,
            minima: minima.to_vec(),
            automated: auto != 0.,
            tool,
            remembered,
            learning,
            curve: curve.as_chunks::<2>().0.to_vec(),
            materials: materials.as_chunks::<4>().0.to_vec(),
            needs: needs.to_vec(),
            outputs: products.as_chunks::<3>().0.to_vec(),
        });
        index as i32
    }
    #[cfg(test)]
    fn produce(
        &mut self,
        dt: f64,
        first: usize,
        count: usize,
        stock: &[f64],
        edits: &[f64],
    ) -> Option<Vec<f64>> {
        let ids: Vec<_> = (first as i64..(first + count) as i64).collect();
        self.produce_sites(dt, &ids, stock, edits, &[])
    }

    /// A nonempty packet replaces the complete priority list. The adapter
    /// never calls this for an empty flush. Reuse only the sequence, never
    /// the stock decisions, even if no order parameters changed.
    pub fn advance(
        &mut self,
        dt: f64,
        sequence: &[i64],
        stock: &[f64],
        edits: &[f64],
        retired: &[i64],
    ) -> Option<Vec<f64>> {
        let mut sites = std::mem::take(&mut self.sequence);
        if !sequence.is_empty() {
            sites.clear();
            sites.extend_from_slice(sequence);
        }
        let result = self.schedule(dt, &sites, stock, edits, retired, true);
        self.sequence = sites;
        result
    }

    /// Each site owns its crew, rate and progress independently of priority.
    /// The ordered IDs, never the map's iteration order, determine who gets
    /// scarce goods. A negative packet index (-1-index) retains the crew.
    #[cfg(test)]
    pub fn produce_sites(
        &mut self,
        dt: f64,
        sites: &[i64],
        stock: &[f64],
        edits: &[f64],
        retired: &[i64],
    ) -> Option<Vec<f64>> {
        self.schedule(dt, sites, stock, edits, retired, false)
    }

    fn schedule(
        &mut self,
        dt: f64,
        sites: &[i64],
        stock: &[f64],
        mut edits: &[f64],
        retired: &[i64],
        sparse: bool,
    ) -> Option<Vec<f64>> {
        if !stock.len().is_multiple_of(2) {
            return None;
        }
        let mut patches = Vec::new();
        while let Some((&index, rest)) = edits.split_first() {
            let keep = index < 0.;
            let i = if keep { -1. - index } else { index };
            let key = *sites.get(i as usize)?;
            let (&header, workers) = rest.split_first_chunk::<10>()?;
            let spec = self.recipes.get(header[0] as usize)?;
            if keep {
                let current = self.orders.get(&key)?;
                if current.header[0] != header[0] || current.header[9] != header[9] {
                    return None;
                }
                patches.push((key, header, None));
                edits = workers;
            } else {
                let len = (header[9] as usize).checked_mul(3 + spec.minima.len())?;
                let (row, tail) = rest.split_at_checked(10usize.checked_add(len)?)?;
                patches.push((key, header, Some(Order::prepare(spec, row)?)));
                edits = tail;
            }
        }
        for &[token, value] in stock.as_chunks::<2>().0 {
            let index = token as usize;
            if index == self.balances.len() {
                self.balances.push(value);
            } else {
                *self.balances.get_mut(index)? = value;
            }
        }
        for id in retired {
            self.orders.remove(id);
        }
        for (id, header, order) in patches {
            if let Some(order) = order {
                self.orders.insert(id, order);
            } else {
                self.orders.get_mut(&id)?.header = header;
            }
        }
        // Only active orders change progress or run worker effects. A
        // blocked order returns just its reason. Its input progress stands.
        let mut report = Vec::with_capacity(sites.len() * 3);
        let mut offered = Vec::new();
        let mut skip = 0;
        for id in sites {
            let order = self.orders.get_mut(id)?;
            let [
                recipe,
                condition,
                progress,
                runs,
                water_slot,
                local_water,
                local_molten,
                steam,
                hot,
                _,
            ] = order.header;
            let spec = self.recipes.get(recipe as usize)?;
            let workers = &order.workers;
            if workers.is_empty() && !spec.automated {
                order.blocked(0., sparse, &mut report, &mut skip);
                continue;
            }
            offered.clear();
            for &[slot, good, grade, source] in &spec.materials {
                let balance = *self.balances.get(slot as usize)?;
                let available = match source as i32 {
                    WATER if slot == water_slot => balance + local_water,
                    MOLTEN => local_molten,
                    _ => balance,
                };
                offered.extend([good, grade, available]);
            }
            let plan = economy::plan(&offered, &spec.needs);
            if plan[0] >= 0. {
                order.blocked(-1. - plan[0], sparse, &mut report, &mut skip);
                continue;
            }
            let multiplier = spec.multiplier(runs, plan[1]);
            let mut blocked = 0.;
            for &[_, qty, dest] in &spec.outputs {
                let amount = qty * multiplier;
                if dest as i32 == STEAM && amount > steam + 1e-6 {
                    blocked = 3.;
                    break;
                }
                if dest as i32 == HOT && amount > hot + 1e-6 {
                    blocked = 4.;
                    break;
                }
            }
            if blocked != 0. {
                order.blocked(blocked, sparse, &mut report, &mut skip);
                continue;
            }
            emit_skip(&mut report, &mut skip);
            order.last_block = None;
            let step = dt * order.rate * condition;
            let mut next = progress + step.max(0.);
            let complete = step > 0. && next >= spec.duration - 1e-6;
            if complete {
                next -= spec.duration;
            }
            order.header[2] = next;
            if complete {
                order.header[3] = runs + 1.;
            }
            report.extend([if complete { 2. } else { 1. }, next, workers.len() as f64]);
            report.extend_from_slice(workers);
            if !complete {
                continue;
            }
            let mut pipe = local_water;
            report.push((plan.len() / 2 - 1) as f64);
            for &[i, amount] in plan[2..].as_chunks::<2>().0 {
                let [slot, _, _, source] = spec.materials[i as usize];
                let mut from_pipe = 0.;
                let remaining = match source as i32 {
                    INSPECT => self.balances[slot as usize],
                    MOLTEN => (local_molten - amount).max(0.),
                    WATER => {
                        from_pipe = pipe.min(amount);
                        pipe -= from_pipe;
                        let v = self.balances.get_mut(water_slot as usize)?;
                        *v = (*v - (amount - from_pipe)).max(0.);
                        *v
                    }
                    _ => {
                        let v = &mut self.balances[slot as usize];
                        *v = (*v - amount).max(0.);
                        *v
                    }
                };
                report.extend([slot, amount, from_pipe, remaining]);
            }
            for &[slot, qty, target] in &spec.outputs {
                let amount = qty * multiplier;
                let mut remaining = 0.;
                if target as i32 == GLOBAL {
                    let v = self.balances.get_mut(slot as usize)?;
                    *v += amount;
                    remaining = *v;
                }
                report.extend([amount, remaining]);
            }
        }
        emit_skip(&mut report, &mut skip);
        Some(report)
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn gate_rechecks_catalogue_changes_in_priority_order() {
        let mut f = Factory::default();
        let mut rules = [
            0., 60., 1., 0., 0., 0., // real recipe, no external capital
            -1., 2., 2., 0., // first capability
            -2., 3., 3., 0., // second capability
            3., 1., 2., 1., // skilled labourer
            4., 0., 0., 0., // emissions
            5., 1., 0., 0., // known goods
        ];
        let key = ("workshop".to_string(), "test".to_string());
        assert_eq!(f.eligibility(key.clone(), &rules), Some(0));
        assert_eq!(f.eligibility(key.clone(), &rules), Some(0));
        for (index, value, reason) in [
            (23, 0., 5),
            (19, 1., 4),
            (17, 0., 3),
            (11, 2., -2),
            (9, 1., -1),
            (5, 1., 2),
            (1, 0., 1),
        ] {
            rules[index] = value;
            assert_eq!(f.eligibility(key.clone(), &rules), Some(reason));
        }
        assert_eq!(f.gates.len(), 1);
        assert_eq!(evaluate(&[0., 60., 0., 1., 0., 0.]), Some(0));
    }

    #[test]
    fn cached_crew_keeps_indices_and_order_until_patched() {
        let mut f = Factory::default();
        f.register(&[1000., 0., 2., 0., 0.], &[], &[], &[], &[0., 1.]);
        let mut patch = vec![0., 0., 1., 0., 0., 0., 0., 0., 0., 0., 3.];
        for (tool, speed) in [(2., 0.5), (1., 2.), (2., 1.)] {
            patch.extend([3., tool, speed, 1.]);
        }
        assert_eq!(
            f.produce(60., 0, 1, &[], &patch).unwrap(),
            [1., 67.5, 2., 0., 2.]
        );
        assert_eq!(
            f.produce(60., 0, 1, &[], &[]).unwrap(),
            [1., 135., 2., 0., 2.]
        );
        patch[3] = 135.;
        patch[11] = (ASSIGNED | PRESENT | COMBAT) as f64;
        patch[16] = 2.;
        patch[22] = 0.;
        assert_eq!(
            f.produce(60., 0, 1, &[], &patch).unwrap(),
            [1., 255., 1., 1.]
        );
    }

    #[test]
    fn qualifications_and_attendance() {
        let spec = Recipe {
            specialist: ADA,
            minima: vec![1., 2.],
            ..Recipe::default()
        };
        let eligible = ASSIGNED | PRESENT | ADA;
        let rate = |flags, level| spec.worker_rate(&[flags as f64, 0., 2., 1., level]);
        assert_eq!(rate(eligible, 2.), Some(2.));
        assert_eq!(rate(eligible | EXPERIENCED, 2.), Some(2.2));
        assert_eq!(rate(eligible, 1.), None);
        for bit in [ASSIGNED, PRESENT, ADA, SERVICE, EATING, COMBAT] {
            assert_eq!(rate(eligible ^ bit, 2.), None);
        }
    }

    #[test]
    fn retained_order_rechecks_stock_in_priority_order() {
        let mut f = Factory::default();
        f.register(
            &[60., 1., 0., 0., 0.],
            &[0., 0., 1., 0.],
            &[0., 1., 0., 1., 0., 1.],
            &[],
            &[0.],
        );
        let mut rows = Vec::new();
        for i in [0., 1.] {
            rows.extend([i, 0., 1., 0., 0., 0., 0., 0., 0., 0., 0.]);
        }
        f.advance(60., &[12, 9], &[0., 1.], &rows, &[]).unwrap();
        assert_eq!(f.orders[&12].header[3], 1.);
        assert_eq!(f.advance(60., &[], &[], &[], &[]).unwrap(), [-1., 6.]);
        // Both stayed blocked, then new stock releases just the first.
        assert_eq!(f.advance(60., &[], &[], &[], &[]).unwrap(), [7.]);
        let first = f.advance(60., &[9, 12], &[0., 1.], &[], &[]).unwrap();
        assert_eq!(first[0], 2.);
        assert_eq!(first.last(), Some(&6.));
        f.advance(60., &[], &[0., 1.], &[], &[]).unwrap();
        assert_eq!(f.orders[&9].header[3], 2.);
        assert_eq!(f.orders[&12].header[3], 1.);
    }
    #[test]
    fn site_reorder_and_header_patch_keep_the_right_workers() {
        let mut f = Factory::default();
        f.register(&[600., 0., 0., 0., 0.], &[], &[], &[], &[0.]);
        let patches = [
            0., 0., 1., 0., 0., 1., 0., 0., 0., 0., 1., 3., 0., 1., 1., 0., 1., 0., 0., 1., 0., 0.,
            0., 0., 1., 3., 0., 0.5,
        ];
        let a = f.produce_sites(60., &[89, 7], &[], &patches, &[]).unwrap();
        assert_eq!([a[1], a[5]], [60., 30.]);
        let header = [-1., 0., 0.5, 30., 0., 1., 0., 0., 0., 0., 1.];
        let b = f.produce_sites(60., &[7, 89], &[], &header, &[]).unwrap();
        assert_eq!([b[1], b[5]], [45., 120.]);
        f.produce_sites(60., &[89], &[], &[], &[7]).unwrap();
        assert_eq!(f.progress(7), None);
        assert_eq!(f.progress(89), Some(180.));
    }

    #[test]
    fn ordered_output_claim_and_worker_checks() {
        let mut f = Factory::default();
        let spec = [60., 0., 2., 0., 0.];
        f.register(&spec, &[], &[], &[0., 2., 0.], &[0.]);
        f.register(
            &spec,
            &[0., 1., 1., 0.],
            &[1., 1., 0., 2., 0., 1.],
            &[],
            &[0.],
        );
        let order = |r, tool| [r, 1., 0., 0., 1., 0., 0., 0., 0., 1., 3., tool, 1.];
        let mut queue = Vec::new();
        for (i, row) in [order(0., 1.), order(0., 2.), order(1., 2.), order(1., 2.)]
            .iter()
            .enumerate()
        {
            queue.push(i as f64);
            queue.extend(row);
        }
        let result = f.produce(60., 0, 4, &[0., 0., 1., 0.], &queue).unwrap();
        assert_eq!(
            result,
            [
                0., 2., 0., 1., 0., 0., 2., 2., 2., 0., 1., 0., 1., 0., 2., 0., 0., -1.
            ]
        );
    }
    #[test]
    fn retained_progress_and_out_of_band_stock_edits() {
        let mut f = Factory::default();
        f.register(
            &[120., 1., 1., 0., 0.],
            &[0., 0., 1., 0.],
            &[0., 1., 0., 1., 0., 1.],
            &[],
            &[0.],
        );
        let order = [0., 0., 1., 0., 0., 0., 0., 0., 0., 0., 0.];
        assert_eq!(
            f.produce(60., 0, 1, &[0., 1.], &order).unwrap(),
            [1., 60., 0.]
        );
        assert_eq!(f.produce(60., 0, 1, &[], &[]).unwrap()[0], 2.);
        assert_eq!(f.produce(60., 0, 1, &[], &[]).unwrap(), [-1.]);
        assert_eq!(f.produce(60., 0, 1, &[0., 3.], &[]).unwrap(), [1., 60., 0.]);
        let mut reset = order;
        reset[3] = 15.;
        assert_eq!(f.produce(60., 0, 1, &[], &reset).unwrap(), [1., 75., 0.]);
    }

    #[test]
    fn local_stock_then_communal_and_no_overflow() {
        let mut f = Factory::default();
        f.register(
            &[60., 1., 1., 0., 0.],
            &[0., 0., 1., 1.],
            &[0., 1., 0., 3., 0., 1.],
            &[1., 1., 4.],
            &[0.],
        );
        let order = [0., 0., 1., 0., 0., 0., 2., 0., 0., 0., 0.];
        assert_eq!(
            f.produce(60., 0, 1, &[0., 1., 1., 0.], &order).unwrap(),
            [3.]
        );
        let mut order = order;
        order[8] = 1.;
        assert_eq!(
            f.produce(60., 0, 1, &[], &order).unwrap(),
            [2., 0., 0., 1., 0., 3., 2., 0., 1., 0.]
        );
    }
}
