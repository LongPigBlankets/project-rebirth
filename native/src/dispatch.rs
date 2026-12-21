//! Compact ordered decisions. State is sampled at the start of each phase.
//! A plan can request an ordered sequence of conditional effects (for
//! example, try taking a bottle before interrupting work for a river trip).
//! External resource availability is tested only at the point of commitment.
const WATER: i32 = 1;
const FOOD: i32 = 2;
const SLEEP: i32 = 3;
const SUPPORT: i32 = 4;
const MOVING: i32 = 1 << 3;
const COMBAT: i32 = 1 << 4;
const INSIDE: i32 = 1 << 5;
const HOLD: i32 = 1 << 6;
const DUE: i32 = 1 << 7;
const TIRED: i32 = 1 << 8;
const THIRST: i32 = 1 << 9;
const HUNGRY: i32 = 1 << 10;
const EATING: i32 = 1 << 11;
const MEAL_OVER: i32 = 1 << 12;
const WAKE: i32 = 1 << 13;
const BED_VALID: i32 = 1 << 14;
const NO_BED: i32 = 1 << 15;
const NO_MEAL: i32 = 1 << 16;
const AWAY: i32 = 1 << 17;
const CARRY: i32 = 1 << 18;
const LOOSE: i32 = 1 << 19;
const IDLE: i32 = 1 << 20;
const REST: i32 = 1 << 21;
const SPECIAL: i32 = 1 << 22;
const NO_POST: i32 = 1 << 23;
const DRIVER: i32 = 1 << 24;
const MANUAL: i32 = 1 << 25;
const AUTO_COOK: i32 = 1 << 26;
const AUTO_REST: i32 = 1 << 27;
const AUTO: i32 = 1 << 28;
const BUSY: i32 = 1 << 29;
const NO_WAKE_TIME: i32 = 1 << 30;

// Values match the Action enum and effect flags in native_dispatch.gd.
const CLEAR: i32 = 1 << 8;
const ACK: i32 = 1 << 9;
const RELEASE: i32 = 1 << 10;
const PROVISION: i32 = 1 << 11;
const CHECK_HOLD: i32 = 1 << 12;
const INTERRUPT: i32 = 1 << 13;
const VISIT: i32 = 1 << 14;
const CHECK_COOK: i32 = 1 << 15;
const REST_TO_IDLE: i32 = 1 << 16;
const TRIM: i32 = 1 << 17;
const RECORD: i32 = 1 << 18;
const IF_WATER: i32 = 1 << 19;
const NONE: i32 = 0;
const RECOVER: i32 = 1;
const SEEK_FOOD: i32 = 2;
const BEDTIME: i32 = 3;
const FINISH_MEAL: i32 = 4;
const EXIT: i32 = 5;
const RESUME: i32 = 6;
const DRINK: i32 = 7;
const WAIT_BED: i32 = 8;
const ARRIVE: i32 = 9;
const LOOSE_TICK: i32 = 10;
const GATHER: i32 = 11;
const AT_WORK: i32 = 12;
const CART: i32 = 13;
const DELIVER: i32 = 14;
const TENT: i32 = 15;
const SEEK_WATER: i32 = 16;
const REPATH: i32 = 17;
const FIRE: i32 = 18;
const AT_SUPPLY: i32 = 1 << 20;
const TRY_PICKUP: i32 = 1 << 21;
const TRY_COOK: i32 = 1 << 22;
// Phase-local facts. No needs flags are supplied to priority().
const COLD: i32 = 1 << 8;
const PILES: i32 = 1 << 9;

fn service(f: i32) -> i32 {
    let task = f & 7;
    if task == SUPPORT || f & EATING != 0 {
        return NONE;
    }
    if f & MEAL_OVER != 0 {
        return FINISH_MEAL;
    }
    if f & INSIDE != 0 {
        return if f & WAKE != 0 || f & BED_VALID == 0 {
            EXIT
        } else {
            NONE
        };
    }
    if task == SLEEP && f & WAKE != 0 && f & NO_WAKE_TIME == 0 {
        return RESUME;
    }
    if f & MOVING != 0 {
        return NONE;
    }
    if task == WATER {
        return DRINK;
    }
    if task == SLEEP && f & NO_BED != 0 {
        return if f & THIRST != 0 {
            SEEK_WATER
        } else {
            WAIT_BED
        };
    }
    // Meal reservation can change the destination before testing distance.
    if f & AWAY != 0 && !(task == FOOD && f & NO_MEAL != 0) {
        return REPATH;
    }
    ARRIVE
}

fn dispatch(f: i32, needs: bool, bedtime: bool) -> i32 {
    let task = f & 7;
    if f & (EATING | COMBAT) != 0
        || task == SUPPORT
        || (task == WATER && f & MOVING != 0)
        || (task == SLEEP
            && f & INSIDE != 0
            && f & (WAKE | NO_WAKE_TIME) == 0
            && f & BED_VALID != 0)
    {
        return NONE;
    }
    let mut effects = CLEAR;
    if f & INSIDE != 0 {
        return effects | service(f);
    }
    if task == 0 && f & HOLD == 0 {
        if !needs {
            return effects;
        }
        if f & DUE == 0 && !bedtime {
            return effects | if f & MOVING == 0 { PROVISION } else { 0 };
        }
        effects |= ACK;
    }
    if needs && f & TIRED != 0 {
        effects |= RELEASE;
        if task != SLEEP && task != WATER {
            return effects | RECOVER;
        }
    } else if f & HOLD != 0 {
        effects |= CHECK_HOLD;
        // An exhausted hold can release here. The live check gates all
        // following effects, including service retries.
    }
    if task != 0 {
        if needs && task != WATER && f & THIRST != 0 {
            return effects
                | INTERRUPT
                | if f & MEAL_OVER != 0 {
                    FINISH_MEAL
                } else {
                    DRINK
                };
        }
        return effects | service(f);
    }
    if !needs {
        return effects;
    }
    effects |= AT_SUPPLY;
    if f & THIRST != 0 {
        effects |= IF_WATER;
    }
    effects
        | if f & HUNGRY != 0 {
            SEEK_FOOD
        } else if bedtime {
            BEDTIME
        } else {
            NONE
        }
}

fn arrival(f: i32) -> i32 {
    if f & COMBAT != 0 {
        return NONE;
    }
    if f & 7 != 0 {
        return service(f);
    }
    if f & BUSY != 0 {
        return TRIM;
    }
    if f & LOOSE != 0 {
        return TRIM | LOOSE_TICK;
    }
    let work = if f & (IDLE | REST) == 0 { RECORD } else { 0 };
    let action = if f & SPECIAL != 0 {
        NONE
    } else if f & NO_POST != 0 {
        GATHER
    } else if f & MOVING == 0 {
        AT_WORK
    } else {
        NONE
    };
    TRIM | work | action
}

fn priority(f: i32, needs: bool) -> i32 {
    if f & COMBAT != 0 {
        return NONE;
    }
    let mut effects = if needs && f & (7 | INSIDE | MANUAL | HOLD) == 0 {
        VISIT
    } else {
        0
    };
    if f & INSIDE != 0 {
        return effects;
    }
    if f & HOLD != 0 {
        effects |= CHECK_HOLD;
    }
    if f & (MANUAL | BUSY | 7) != 0 {
        return effects;
    }
    if f & DRIVER != 0 {
        return effects | CART;
    }
    if f & AUTO_COOK != 0 {
        effects |= CHECK_COOK;
    }
    if f & AUTO_REST != 0 {
        effects |= REST_TO_IDLE;
    }
    if f & (IDLE | AUTO_COOK | AUTO_REST) == 0 || f & (MOVING | AUTO) == MOVING {
        return effects;
    }
    if f & CARRY != 0 {
        return effects | DELIVER;
    }
    if f & PILES != 0 {
        effects |= TRY_PICKUP;
    }
    effects | TRY_COOK | if f & COLD != 0 { FIRE } else { TENT }
}

// Simulation slots are stable until the adapter detects a different
// instance, revision or ordering. Movement and needs update the same rows
// used for decisions and the next immutable presentation generation.
#[derive(Default, Clone)]
pub struct Actor {
    flags: i32,
    meal: f64,
    wake: f64,
    target: godot::prelude::Vector3,
    pub motion: Option<[f64; 5]>, // x,y,z,animation,retry
    pub vitals: crate::settlement::Vitals,
}

#[derive(Default)]
pub struct Population(pub Vec<Actor>);

impl Population {
    pub fn moved(&mut self, slot: usize, x: f32, z: f32, animation: f64, retry: f64) {
        if let Some(row) = self.0.get_mut(slot) {
            row.motion = Some([x as f64, 0., z as f64, animation, retry]);
        }
    }

    // Commands, interrupts and load can replace timers since the most
    // recent drain. Bit 5 selects explicit hold and wake flags in that case.
    pub fn decide(
        &mut self,
        phase: i32,
        policy: i32,
        [now, sleep_duration]: [f64; 2],
        live: &[u8],
        changes: &[f64],
        positions: &[f64],
    ) -> Option<Vec<i32>> {
        let (updates, tail) = changes.as_chunks::<7>();
        let (points, extra) = positions.as_chunks::<4>();
        if !tail.is_empty() || !extra.is_empty() || !(0..=2).contains(&phase) {
            return None;
        }
        if self.0.len() < live.len() {
            self.0.resize_with(live.len(), Actor::default);
        }
        for &[slot, flags, meal, wake, x, y, z] in updates {
            let row = self.0.get_mut(slot as usize)?;
            row.flags = flags as i32;
            row.meal = meal;
            row.wake = wake;
            row.target = godot::prelude::Vector3::new(x as f32, y as f32, z as f32);
        }
        for &[slot, x, y, z] in points {
            // A service can send the already solved position back during
            // arrival. Preserve the animation and retry columns for publication.
            let row = self.0.get_mut(slot as usize)?;
            if row.motion.is_none_or(|pose| pose[..3] != [x, y, z]) {
                row.motion = Some([x, y, z, 0., 0.]);
            }
        }
        let needs = policy & 1 != 0;
        let bedtime = policy & 2 != 0;
        let mut out = Vec::with_capacity(live.len());
        for (row, &dynamic) in self.0.iter().zip(live) {
            let mut flags = row.flags;
            if dynamic & 1 != 0 {
                flags |= MOVING;
            }
            if dynamic & 2 != 0 {
                flags |= COMBAT;
            }
            if dynamic & 4 != 0 {
                flags |= DUE;
            }
            if dynamic & 8 != 0 {
                flags |= BED_VALID;
            }
            let (held, rested) = if dynamic & 32 != 0 {
                (dynamic & 64 != 0, dynamic & 128 != 0)
            } else {
                (
                    row.vitals.hold > 0.,
                    row.vitals.sleep_progress >= sleep_duration,
                )
            };
            if held {
                flags |= HOLD;
            }
            if rested && row.wake < 0. {
                flags |= WAKE;
            }
            if phase == 2 {
                // COLD and PILES reuse the dispatch TIRED and THIRST bits.
                flags &= !(TIRED | THIRST);
                if dynamic & 16 != 0 {
                    flags |= COLD;
                }
                if policy & 4 != 0 {
                    flags |= PILES;
                }
                out.push(priority(flags, needs));
                continue;
            }
            if row.meal > now {
                flags |= EATING;
            } else if row.meal > 0. {
                flags |= MEAL_OVER;
            }
            if row.wake >= 0. && now >= row.wake {
                flags |= WAKE;
            }
            if flags & 7 != 0 && flags & MOVING == 0 {
                let [x, y, z, ..] = row.motion?;
                let point = godot::prelude::Vector3::new(x as f32, y as f32, z as f32);
                if point.distance_to(row.target) >= 1.5 {
                    flags |= AWAY;
                }
            }
            out.push(if phase == 0 {
                dispatch(flags, needs, bedtime)
            } else {
                arrival(flags)
            });
        }
        Some(out)
    }
}

/// Speculative requests only. Conditional effects can still redirect an
/// actor during live dispatch. Rotate by roster slot, before filtering.
pub fn sleep_requests(ops: &[i32], start: usize, retry: bool, minimum: usize) -> Vec<i32> {
    if ops.len() < minimum || start >= ops.len() {
        return vec![];
    }
    let mut slots = Vec::new();
    for i in (start..ops.len()).chain(0..start) {
        let action = ops[i] & 255;
        if matches!(action, RECOVER | BEDTIME) || (retry && action == WAIT_BED) {
            slots.push(i as i32);
        }
    }
    if slots.len() < minimum { vec![] } else { slots }
}

pub fn plan(phase: i32, needs: bool, bedtime: bool, rows: &[i32]) -> Vec<i32> {
    rows.iter()
        .map(|&f| match phase {
            0 => dispatch(f, needs, bedtime),
            1 => arrival(f),
            2 => priority(f, needs),
            _ => NONE,
        })
        .collect()
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn retained_timers_and_external_overrides() {
        let mut pop = Population::default();
        let patch = [
            0.,
            (SLEEP | INSIDE | NO_WAKE_TIME) as f64,
            0.,
            -1.,
            0.,
            0.,
            0.,
        ];
        let positions = [0.; 4];
        let clock = [3600., 120.];
        assert_eq!(
            pop.decide(1, 1, clock, &[8], &patch, &positions).unwrap(),
            [NONE]
        );
        pop.advance(120., false, &[0.], &[1], &[0.; 9]);
        assert_eq!(pop.decide(1, 1, clock, &[8], &[], &[]).unwrap(), [EXIT]);
        assert_eq!(
            pop.decide(1, 1, clock, &[8 | 32], &[], &[]).unwrap(),
            [NONE]
        );
    }

    #[test]
    fn sleep_requests_follow_dispatch_rotation_and_retry_cadence() {
        let ops = [
            CLEAR | RECOVER,
            WAIT_BED,
            SEEK_FOOD,
            AT_SUPPLY | BEDTIME,
            EXIT,
        ];
        assert_eq!(sleep_requests(&ops, 2, false, 2), [3, 0]);
        assert_eq!(sleep_requests(&ops, 1, true, 2), [1, 3, 0]);
        assert!(sleep_requests(&ops, 1, false, 3).is_empty());
        assert!(sleep_requests(&[], 0, true, 1).is_empty());
    }
    #[test]
    fn ordered_recovery_drink_meal_and_sleep() {
        assert_eq!(
            dispatch(TIRED | THIRST | DUE, true, true),
            CLEAR | ACK | RELEASE | RECOVER
        );
        assert_eq!(
            dispatch(THIRST | HUNGRY | DUE, true, true),
            CLEAR | ACK | AT_SUPPLY | IF_WATER | SEEK_FOOD
        );
        assert_eq!(
            dispatch(FOOD | THIRST, true, true),
            CLEAR | INTERRUPT | DRINK
        );
        assert_eq!(
            dispatch(FOOD | THIRST | MEAL_OVER, true, false),
            CLEAR | INTERRUPT | FINISH_MEAL
        );
        assert_eq!(dispatch(SLEEP | INSIDE | BED_VALID, true, true), NONE);
        assert_eq!(arrival(SLEEP | INSIDE | WAKE | BED_VALID), EXIT);
        assert_eq!(arrival(WATER | MOVING), NONE);
        assert_eq!(arrival(FOOD | AWAY | NO_MEAL), ARRIVE);
        assert_eq!(arrival(FOOD | AWAY), REPATH);
        assert_eq!(
            priority(COLD | IDLE | PILES, false),
            TRY_PICKUP | TRY_COOK | FIRE
        );
        assert_eq!(priority(CARRY | IDLE, true), VISIT | DELIVER);
        assert_eq!(priority(DRIVER | MANUAL, true), NONE);
    }
}
