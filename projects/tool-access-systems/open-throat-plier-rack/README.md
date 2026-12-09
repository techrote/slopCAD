# Open-throat plier and cutter rack

A horizontal rack for three closed tools. Open-front U lands support measured hinge shoulders; paired rear pads support their handles. A guarded front bay protects jaw tips, while large through-windows let fingers lift from below.

**Experimental / Draft / HOLD; unprinted.** Defaults are explicit assumed closed-tool envelopes, not manufacturer replicas.

## Files and controls

Use [params.json](params.json) and [../model.py](../model.py). The single printable part is plier-rack.stl / plier-rack.step. exports.json and both validation receipts identify the actual geometry.

    python tools/fabrication2.py generate --family tool-access-systems --variant open-throat-plier-rack

| Control | Default |
| --- | --- |
| Assumed overall lengths | 150 / 170 / 190 mm |
| Lane pitch | 60 mm |
| Body / handle support Y | −30 / +55 mm |
| Body / handle contact Z | 18 / 18 mm |
| Floor / frame rails | 4 / 7 mm |
| Throat / handle total allowance | 1.0 / 1.0 mm |
| Lift-window width | 38 mm |
| Nominal print envelope | About 180 × 210 × 22 mm; measured export takes precedence |

Each tool entry exposes head length, neck width, hinge-bearing width/length, body height, underbody drop, closed-handle envelope, handle diameter/spacing, separate support datums and assumed mass. Some dimensions drive CAD; others drive the explicitly declared fit witness.

## Support and access

The U land opens toward −Y. Narrower neck and head envelopes pass between its arms; wider hinge shoulders rest on both sides. The validator measures actual throat width and shoulder overlap, then checks the conservative head/neck/shoulder and circular-handle envelope against imported STEP.

Separate handle pads have outer cheeks. The shoulders provide the positive-area bearing witness. Jaw projections remain above the front floor and short of its end guard. Lift vertically through the open top; the tool need not pass through a closed loop.

## Real-tool checklist

Close the tool normally. Identify real body/hinge bearing regions that avoid cutting edges, springs and locks. Measure those regions and their heights relative to the closed handles. Measure the lowest jaw projection, maximum closed width, head length and total length.

Print the yoke coupon first. Set body and handle heights to the real tool, regenerate and revalidate. Confirm both shoulder pads bear, handles sit naturally without flexing, tips remain clear and fingers reach through the middle opening. Spring-open storage is not qualified by the default closed envelope.

Print base-down and inspect the through-window frame and support-pad top paths. The rack has no rated drop, impact or carrying load.
