# Rest and housing

How much rest a night gives depends on where someone sleeps:

> hours slept × quality × heating × habituation = hours of rest

A settler needs 8 hours of rest a day, or 10 after any work in the past 24 hours. Meeting that need in full restores 24 hours to the rest reserve, which drains by an hour for every hour awake.

| Place | Quality | Heating | 8 hours give |
|---|---|---|---|
| Open ground, including camping at a site | none | 0.14 | 1.1 h |
| Tent | 0.56 | 0.7 | 3.1 h |
| G1 housing | 0.7 | 0.84, or 0.98 insulated | 4.7 h or 5.5 h |
| G1 housing, heated | 0.7 | 1.4 | 7.8 h |
| G2 housing, heated | 0.98 | 1.4 | 11 h |
| G3 housing, heated | 1.26 | 1.4 | 14.1 h |
| G4 housing, heated | 1.4 | 1.4 | 15.7 h |

The code keeps the base numbers (tent 0.4, housing 0.5, 0.7, 0.9 and 1, heating 0.1 to 1) and multiplies each of them by `SCALE`, 1.4. The mine apartments, at G1, are the only housing so far.

## Well Rested

Where quality × heating is above 1, the rest beyond the hours slept is stored on top of a full reserve. While any of it is left the settler is Well Rested and works 5% faster. It drains first, and only then does the reserve start to fall. Eight hours give 9 hours of it in heated G2 housing, 18 hours at G3 and 23 hours at G4, so from G3 up it lasts the whole day. Unheated G3 and G4 housing give some too: 1.4 and 4.2 hours, or 5.6 and 8.9 hours when insulated.

Anyone who wakes with more than 6 hours of it **woke up on the right side of the bed**. They work 10% faster for the next 8 hours. This replaces the 5%, which returns afterwards if any Well Rested is left. A full night in heated G2 housing is enough.

The reserve has to be full first, so someone exhausted gets less of the bonus on the first night. Habituation fills the reserve sooner but never makes anyone Well Rested.

## Habituation

Settlers arrive used to the open ground. A tent then rests them ×5, and a house or flat ×3. Each bonus fades evenly to ×1 over 120 days of living there. Time in a tent does not use up the bonus for housing. Living somewhere worse brings a bonus back at the same pace, so a single rough night does not reset it.

A settler's panel shows both bonuses. A building's panel shows the share of a day's rest that 8 hours there restore, before habituation.

## Heating and insulation

The apartments' panel has both. Insulation takes 40 units of any grade from Storage, once. Heating burns fuel from Storage by the hour, only while someone sleeps there: 4 wood, or 2 charcoal, fuel coal or metallurgical coal. Electric heating takes 5 kW from running generators. If fuel or power runs out, the rest of the night counts as unheated. These amounts are provisional. Tents cannot be heated.

## When people sleep

The night runs from 22:00 to 06:00. Someone below 20% rest who has not slept for a whole day also goes to bed at once, for 8 hours. A poor bed leaves people below 20%, but does not send them back to bed.

Rest is one of six equal parts of health, which sets work speed. A healthy settler with no rest works about 17% slower than a fully rested one.

[accommodation.gd](../scripts/accommodation.gd) holds the numbers. `tests/accommodation_test.gd` checks them.
