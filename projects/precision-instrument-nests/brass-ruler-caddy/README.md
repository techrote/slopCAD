# Brass & Ruler Caddy

A compact working station for a small brass caliper, a 150 mm-class rule, a scribe or pencil, and small loose accessories. Approximately 80 mm-class brass instruments can be accommodated after measuring their full body and positioning the supports. Each instrument has its own horizontal bay. A raised-rim cup lifts out for sorting or cleaning.

**Experimental / Draft / HOLD. The supplied dimensions are configurable design envelopes, not manufacturer measurements.**

## Files

| Part | STL | STEP | Quantity |
| --- | --- | --- | ---: |
| Caddy | [caddy-body.stl](caddy-body.stl) | [caddy-body.step](caddy-body.step) | 1 |
| Brass-caliper saddle | [brass-saddle.stl](brass-saddle.stl) | [brass-saddle.step](brass-saddle.step) | 2 |
| Removable sorting cup | [parts-cup.stl](parts-cup.stl) | [parts-cup.step](parts-cup.step) | 1 |

Source: [model.py](../model.py) and [params.json](params.json). Views: [actual STL cross-sections](cross-sections.svg). Evidence: [shared geometry](validation.json), [family qualification](family-validation.json), [export identities](exports.json).

## Dimensions and layout

The caddy body is **220 × 116 × 18 mm**. The cup's grasp rim reaches **21.5 mm** when seated. It is 38 × 47 mm externally, with 2.8 mm walls and floor and 0.4 mm receiver clearance on each side.

The small-caliper design envelope is **154 × 44 mm**. An “80 mm” description alone does not establish the instrument's whole-body dimensions; measure the actual caliper and change both the bay and the support positions as needed. The demonstrated 150-class rule is **170 × 24 × 1.2 mm** overall. The separate scribe channel is **184 × 12 mm**.

The caliper rests at Z=8.8 mm on two removable saddles at X=−44 and 30 mm, Y=35 mm. The assumed 3 mm downward head/slider projection leaves 2.2 mm above the floor. The rule also sits at Z=8.8 mm on broad integral transverse rests; its thin edge remains reachable through the front hand opening.

## Fitting and assembly

Measure the actual instruments, including their ends, depth rod, jaws and movable slider. Adjust the parameters and `clearance_witness`; place supports under rigid nonmoving areas, not under a jaw or slider. Print the [fit coupon](../fit-coupon/) before the full caddy.

Print all parts base down as supplied. Drop the cup vertically into its receiver; the raised rim is the handle. Lower the two saddle feet into their sockets. Optional nonabrasive liners are not included and alter contact height.

The cup is free lifting, not retained for travel. The caddy is intended for a level desktop. Carrying it does not secure sharp tools or loose parts.

## Qualification

Actual exported geometry is used to measure walls, floors, channel openings and cup clearance. Imported STEP solids verify cup/support insertion and removal and noninterference of the explicitly assumed caliper/ruler envelopes. The cup's minimum clearance is measured between complete polygons including corner facets.

Physical fit, instrument finish, loaded stability during handling and printed strength remain provisional. Keep delicate surfaces clean and do not use this accessory as a clamping or measuring fixture.
