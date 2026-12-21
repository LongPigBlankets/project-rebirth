//! Ordered inventory plans and proximity-based practice.
use godot::prelude::Vector3;
use std::collections::HashMap;

// Stock in the exact legacy grade order: [good, grade, available].
// Requirements: [good, minimum, maximum, quantity, optional, penalty].
// Output: [missing requirement or -1, multiplier, token slot, amount, ...].
// Optional lines are atomic. Revert their deductions if a grade is missing.
pub fn plan(stock: &[f64], requirements: &[f64]) -> Vec<f64> {
    let (stock, st) = stock.as_chunks::<3>();
    let (lines, rt) = requirements.as_chunks::<6>();
    if !st.is_empty() || !rt.is_empty() {
        return vec![];
    }
    let mut selected = vec![0.; stock.len()];
    let mut order = vec![];
    let mut multiplier = 1.;
    for optional in [false, true] {
        for (idx, &[good, low, high, qty, flag, penalty]) in lines.iter().enumerate() {
            if (flag != 0.) != optional {
                continue;
            }
            let mut left = qty;
            let mut trial = vec![];
            for (i, &[material, grade, available]) in stock.iter().enumerate() {
                if material != good || grade < low || (high > 0. && grade > high) {
                    continue;
                }
                let used = left.min((available - selected[i]).max(0.));
                if used > 0. {
                    trial.push((i, used));
                    left -= used;
                }
                if left <= 1e-6 {
                    break;
                }
            }
            if left > 1e-6 {
                if optional {
                    multiplier *= penalty;
                    continue;
                }
                // Continue evaluating penalties just as the original trial
                // planner did when a mandatory requirement was missing.
                let penalty = lines.iter().filter(|e| e[4] != 0.).map(|e| e[5]).product();
                return vec![idx as f64, penalty];
            }
            for (i, used) in trial {
                if selected[i] == 0. {
                    order.push(i);
                }
                selected[i] += used;
            }
        }
    }
    let mut out = vec![-1., multiplier];
    for i in order {
        out.extend([i as f64, selected[i]])
    }
    out
}

pub fn practice(positions: &[Vector3], jobs: &[i32]) -> Vec<i32> {
    let (jobs, tail) = jobs.as_chunks::<2>();
    if !tail.is_empty() || jobs.len() != positions.len() {
        return vec![];
    }
    let mut grid = HashMap::<_, Vec<usize>>::new();
    let cell = |p: Vector3| {
        (
            (p.x as f64 / 10.).floor() as i32,
            (p.z as f64 / 10.).floor() as i32,
        )
    };
    for (i, &p) in positions.iter().enumerate() {
        let (x, z) = cell(p);
        grid.entry((jobs[i][0], x, z)).or_default().push(i);
    }
    positions
        .iter()
        .enumerate()
        .map(|(i, &point)| {
            if jobs[i][1] > 0 {
                return -1;
            }
            let (x, z) = cell(point);
            let mut mode = 0;
            for dx in -1..=1 {
                for dz in -1..=1 {
                    if let Some(group) = grid.get(&(jobs[i][0], x + dx, z + dz)) {
                        for &j in group {
                            if i != j && point.distance_squared_to(positions[j]) <= 100. {
                                if jobs[j][1] > 0 {
                                    return 2;
                                }
                                mode = 1;
                            }
                        }
                    }
                }
            }
            mode
        })
        .collect()
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn grade_order_and_optional_rollback() {
        let stock = [1., 1., 1., 1., 2., 2.];
        let needs = [
            1., 2., 0., 1., 0., 1., 1., 1., 0., 3., 1., 0.5, 1., 1., 0., 2., 1., 0.25,
        ];
        assert_eq!(plan(&stock, &needs), [-1., 0.5, 1., 2., 0., 1.]);
        assert_eq!(plan(&[], &needs), [0., 0.125]);
    }
    #[test]
    fn mentor_in_range_and_matching_domain() {
        let points = [Vector3::ZERO, Vector3::RIGHT * 10., Vector3::LEFT];
        assert_eq!(practice(&points, &[1, 0, 1, 1, 2, 0]), [2, -1, 0]);
    }
}
