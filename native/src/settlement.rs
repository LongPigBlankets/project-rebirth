//! Persistent simulation state. No Godot objects are retained by these tables.
use godot::prelude::Vector3;

#[derive(Default)]
pub struct Clock {
    pub elapsed: f64,
    pub pending: f64,
    pub remainder: f64,
}
impl Clock {
    pub fn step(&mut self, cadence: f64, minute: f64) -> Option<f64> {
        let dt = cadence.min(minute - self.remainder);
        if !(dt > 0. && self.pending + 1e-7 >= dt) {
            return None;
        }
        self.pending = (self.pending - dt).max(0.);
        self.elapsed += dt;
        self.remainder += dt;
        if self.remainder >= minute - 1e-6 {
            self.remainder = 0.;
        }
        Some(dt)
    }
}

// The adapter sends a replacement if an actor changes slot or a command,
// service, editor or load changes a counter. Ordinary ticks carry only effort.
#[derive(Clone, Copy, Default)]
pub(crate) struct Vitals {
    food: f64,
    water: f64,
    rest: f64,
    credit: f64,
    drain: f64,
    awake: f64,
    pub(crate) sleep_progress: f64,
    pub(crate) hold: f64,
}
impl crate::dispatch::Population {
    // First four columns form a detachable timer frame. On a half hour
    // append three additional columns per person after the whole frame.
    pub fn advance(
        &mut self,
        dt: f64,
        due: bool,
        effort: &[f64],
        flags: &[u8],
        changes: &[f64],
    ) -> Vec<f64> {
        if effort.len() != flags.len() {
            return vec![];
        }
        let (updates, tail) = changes.as_chunks::<9>();
        if !tail.is_empty() || updates.iter().any(|x| x[0] as usize >= effort.len()) {
            return vec![];
        }
        self.0.resize_with(effort.len(), Default::default);
        for &[
            slot,
            food,
            water,
            rest,
            credit,
            drain,
            awake,
            sleep_progress,
            hold,
        ] in updates
        {
            self.0[slot as usize].vitals = Vitals {
                food,
                water,
                rest,
                credit,
                drain,
                awake,
                sleep_progress,
                hold,
            };
        }
        let mut result = Vec::with_capacity(effort.len() * if due { 7 } else { 4 });
        for ((actor, &up), &status) in self.0.iter_mut().zip(effort).zip(flags) {
            let s = &mut actor.vitals;
            let drain = dt + 0.5 * up.clamp(0., dt);
            s.drain += drain;
            if status & 1 == 0 {
                s.awake += drain;
            } else {
                s.sleep_progress += dt;
            }
            if status & 2 != 0 {
                s.hold = (s.hold - dt).max(0.);
            }
            if due {
                s.food = (s.food - s.drain).max(0.);
                s.water = (s.water - (s.drain - s.credit)).max(0.);
                s.rest = (s.rest - s.awake).max(0.);
                s.credit = 0.;
                s.drain = 0.;
                s.awake = 0.;
            }
            result.extend([s.drain, s.awake, s.sleep_progress, s.hold]);
        }
        if due {
            for actor in &self.0 {
                let s = &actor.vitals;
                result.extend([s.food, s.water, s.rest]);
            }
        }
        result
    }
}

/// Hourly happiness and health. Work history and health components are
/// sampled once at the hour, after midnight skill changes.
pub fn wellbeing(days: f64, step: f64, rows: &[f64]) -> Vec<f64> {
    let approach = |v: f64, target: f64| {
        let gap = target - v;
        if gap.abs() <= step {
            target
        } else {
            v + step.copysign(gap)
        }
    };
    let mut result = Vec::with_capacity(2 * (rows.len() / 7));
    for &[work, food, water, fun, happy, health, target] in rows.as_chunks::<7>().0 {
        let overtime = ((work / days - 8.) / 8.).clamp(0., 2.);
        let goal = (-6. + 8. * food + 3. * water + 5. * fun - 5. * overtime).clamp(-10., 10.);
        result.extend([approach(happy, goal), approach(health, target)]);
    }
    result
}

/// Compare in original cache and actor order, with Godot real_t rounding.
pub fn discover(
    positions: &[Vector3],
    eligible: &[i32],
    sites: &[Vector3],
    rules: &[f64],
) -> Vec<i32> {
    if sites.len() * 2 != rules.len() {
        return vec![];
    }
    let mut result = vec![];
    for (i, site) in sites.iter().enumerate() {
        for &[skill, actor] in eligible.as_chunks::<2>().0 {
            if skill != rules[i * 2] as i32 {
                continue;
            }
            if let Some(p) = positions.get(actor as usize)
                && (p.distance_to(*site) as f64) <= rules[i * 2 + 1]
            {
                result.extend([i as i32, actor]);
                break;
            }
        }
    }
    result
}

/// Serial first-claim-wins allocation, in dispatch order. Unreachable and
/// occupied banks never take part. The first equal-distance bank wins.
pub fn reserve_banks(
    points: &[Vector3],
    groups: &[i32],
    banks: &[Vector3],
    components: &[i32],
) -> Vec<i32> {
    if points.len() != groups.len() || banks.len() != components.len() {
        return vec![];
    }
    let mut open = components.to_vec();
    let mut out = Vec::with_capacity(points.len());
    for (&from, &group) in points.iter().zip(groups) {
        let mut best = f32::INFINITY;
        let mut index = -1;
        if group > 0 {
            for (i, &bank) in banks.iter().enumerate() {
                if open[i] != group {
                    continue;
                }
                let d = from.distance_squared_to(bank);
                if d < best {
                    best = d;
                    index = i as i32;
                }
            }
        }
        if index >= 0 {
            open[index as usize] = 0;
        }
        out.push(index);
    }
    out
}

/// Compute nearest eligible civilian for all hostile units. Ties retain input order.
pub fn targets(positions: &[Vector3], enemies: &[Vector3]) -> Vec<i32> {
    enemies
        .iter()
        .map(|e| {
            let mut index = -1;
            let mut nearest = f32::INFINITY;
            for (i, &p) in positions.iter().enumerate() {
                let gap = e.distance_squared_to(p);
                if gap < nearest {
                    nearest = gap;
                    index = i as i32;
                }
            }
            index
        })
        .collect()
}

/// Cooldowns expire before an attack. The caller resolves range, cover,
/// siege damage and target disappearance in ordered attack slots.
pub fn cooldowns(dt: f64, rows: &[f64]) -> Vec<f64> {
    rows.iter().map(|x| (x - dt).max(0.)).collect()
}

/// Use the caller's ordered hit list. No removal until every hit lands.
pub fn hits(hp: &[f64], strikes: &[f64]) -> Vec<f64> {
    let mut state = hp.to_vec();
    let mut result = Vec::new();
    for &[actor, damage] in strikes.as_chunks::<2>().0 {
        let Some(health) = state.get_mut(actor as usize) else {
            return vec![];
        };
        *health = (*health - damage).max(0.);
        result.push(*health);
    }
    result
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn partial_and_combat_minutes() {
        let mut c = Clock {
            elapsed: 40.,
            pending: 80.,
            remainder: 40.,
        };
        assert_eq!(c.step(60., 60.), Some(20.));
        assert_eq!(c.step(20., 60.), Some(20.));
        assert_eq!(c.step(60., 60.), Some(40.));
        assert_eq!(c.step(60., 60.), None);
        assert_eq!((c.elapsed, c.remainder, c.pending), (120., 0., 0.));
    }
    #[test]
    fn partial_drink_and_sleep() {
        let mut n = crate::dispatch::Population::default();
        assert_eq!(
            n.advance(
                60.,
                false,
                &[20.],
                &[2],
                &[0., 500., 500., 500., 30., 20., 10., 0., 90.]
            ),
            [90., 80., 0., 30.]
        );
        assert_eq!(
            n.advance(60., true, &[0.], &[1], &[]),
            [0., 0., 60., 30., 350., 380., 420.]
        );
        assert_eq!(
            n.advance(
                60.,
                true,
                &[0.],
                &[0],
                &[0., 100., 200., 300., 0., 0., 0., 0., 0.]
            ),
            [0., 0., 0., 0., 40., 140., 240.]
        );
    }
    #[test]
    fn wellbeing_clamps_and_stops_at_target() {
        let rows = [8., 1., 0., 0., 1.99, 1., 1., 24., 0., 0., 0., 0., 0., 10.];
        assert_eq!(wellbeing(1., 0.1, &rows), [2., 1., -0.1, 0.1]);
    }
    #[test]
    fn access_order_and_islands() {
        let p = Vector3::ZERO;
        assert_eq!(
            reserve_banks(
                &[p, p, p, p],
                &[1, 1, 1, 2],
                &[Vector3::RIGHT, Vector3::LEFT, p],
                &[1, 1, 2]
            ),
            [0, 1, -1, 2]
        );
        assert_eq!(hits(&[10., 2.], &[0., 6., 1., 4., 0., 6.]), [4., 0., 0.]);
    }
}
