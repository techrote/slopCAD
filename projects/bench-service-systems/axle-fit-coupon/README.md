# Axle cradle and keeper section

A literal 35 × 48 mm crop of one production tower, its axle and its keeper.
It preserves the real flat bearing, open cradle width, axial notch shoulders
and retainer geometry. It is an inspection and fit coupon, not a scaled-down
spool stand or a separate product. Deliberately cut faces reveal the section.

Print one `axle-seat-section` base-down, one `axle-test-bar` on its exported
flat side and one `axle-test-keeper` flat. Seat the short axle, then lower the
keeper into the exposed notch. Verify actual bearing, hand removal and free
clearances using the material and process intended for the full stand.
Remove the keeper before lifting the axle.

The nested `spool` object in [params.json](params.json) carries the production
dimensions; match it when changing the full stand. Independent checks pose
the actual exported solids, measure the single tower contact and keeper
roof contact, test downward stops and lifted no-contact controls, and inspect
the notch and cradle widths. The full-span beam and reel clearance assessments
belong to the production cradle; this short coupon does not rate that span.

```bash
python tools/fabrication2.py generate --family bench-service-systems --variant axle-fit-coupon --output build/regenerated
```

Shared [model.py](../model.py) is editable. STL, STEP, mesh section SVGs and
matching JSON receipts accompany each generated part. See
[the production cradle](../spool-payout-cradle/README.md) for loading limits
and [family notes](../README.md) for the common qualification scope.
