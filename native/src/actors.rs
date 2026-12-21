//! Movement slots belong to the previous solved frame, independently of
//! collision order. Validate the complete input before moving any owned paths.
use crate::movement::{Person, V};
use godot::prelude::Vector3;

// Match Patch in native_movement.gd. Negative slots mean a new actor (-1)
// or a patch to a previous actor (-2 - index). A new row starts with its ID.
const POSE: u8 = 1;
const PARAMETERS: u8 = 2;
const VEHICLE: u8 = 4;
const ROUTE: u8 = 8;
const ALL: u8 = POSE | PARAMETERS | VEHICLE | ROUTE;

struct Row<'a> {
    previous: Option<usize>,
    mask: u8,
    data: &'a [f64],
    route: &'a [Vector3],
}

fn decode<'a>(
    old_count: usize,
    order: &[i32],
    mut data: &'a [f64],
    mut points: &'a [Vector3],
) -> Option<Vec<Row<'a>>> {
    if points.iter().any(|p| p.y != 0. || !p.is_finite()) {
        return None;
    }
    let mut used = vec![false; old_count];
    let mut result = Vec::with_capacity(order.len());
    for &slot in order {
        let (previous, mask) = match slot {
            -1 => (None, ALL),
            n if n < -1 => {
                let (&value, rest) = data.split_first()?;
                let mask = value as u8;
                if mask == 0 || mask > ALL || value != mask as f64 {
                    return None;
                }
                data = rest;
                (Some(n.unsigned_abs() as usize - 2), mask)
            }
            n => (Some(n as usize), 0),
        };
        if let Some(i) = previous
            && std::mem::replace(used.get_mut(i)?, true)
        {
            return None;
        }
        let mut n = usize::from(previous.is_none());
        if mask & POSE != 0 {
            n += 4;
        }
        if mask & PARAMETERS != 0 {
            let speed = *data.get(n)?;
            if !(0.0..=1.).contains(&speed) || speed == 0. {
                return None;
            }
            n += 2;
        }
        if mask & VEHICLE != 0 {
            n += 2;
        }
        let (fields, rest) = data.split_at_checked(n)?;
        data = rest;
        let mut route = &points[..0];
        if mask & ROUTE != 0 {
            let (&length, rest) = data.split_first()?;
            if length != length as usize as f64 {
                return None;
            }
            (route, points) = points.split_at_checked(length as usize)?;
            data = rest;
        }
        result.push(Row {
            previous,
            mask,
            data: fields,
            route,
        });
    }
    (data.is_empty() && points.is_empty()).then_some(result)
}

pub fn assemble(
    old: &mut [Person],
    order: &[i32],
    data: &[f64],
    points: &[Vector3],
) -> Option<Vec<Person>> {
    let rows = decode(old.len(), order, data, points)?;
    let mut next = Vec::with_capacity(rows.len());
    for row in rows {
        let mut fields = row.data.iter().copied();
        let mut p = if let Some(i) = row.previous {
            std::mem::take(&mut old[i])
        } else {
            Person {
                id: fields.next().unwrap() as u32,
                ..Default::default()
            }
        };
        p.rerouted = false;
        p.moved = false;
        p.up = 0.;
        if row.mask & POSE != 0 {
            p.p = V(fields.next().unwrap() as f32, fields.next().unwrap() as f32);
            p.retry = fields.next().unwrap();
            p.animation = fields.next().unwrap();
        }
        if row.mask & PARAMETERS != 0 {
            p.speed = fields.next().unwrap();
            p.flags = fields.next().unwrap() as u32;
        }
        if row.mask & VEHICLE != 0 {
            p.fuel = fields.next().unwrap();
            p.driven = fields.next().unwrap();
        }
        if row.mask & ROUTE != 0 {
            p.head = 0;
            p.path = row.route.iter().map(|v| V(v.x, v.z)).collect();
        }
        next.push(p);
    }
    Some(next)
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn reorder_and_patch_keep_cursor_and_vehicle() {
        let mut old = [
            Person::default(),
            Person {
                id: 17,
                head: 1,
                path: vec![V(1., 2.), V(3., 4.)].into(),
                fuel: 20.,
                ..Default::default()
            },
        ];
        // Even an error late in the packet must leave the last good frame intact.
        assert!(assemble(&mut old, &[1, 1], &[], &[]).is_none());
        assert!(assemble(&mut old, &[1, -2], &[8., 3.], &[]).is_none());
        let mut next = assemble(&mut old, &[-3, 0], &[2., 0.3, 4.], &[]).unwrap();
        assert_eq!(
            (next[0].id, next[0].head, next[0].fuel, next[0].speed),
            (17, 1, 20., 0.3)
        );
        let changed = assemble(&mut next, &[-2], &[8., 1.], &[Vector3::RIGHT]).unwrap();
        assert_eq!(*changed[0].path, [V(1., 0.)]);
        assert_eq!(changed[0].head, 0);
    }
}
