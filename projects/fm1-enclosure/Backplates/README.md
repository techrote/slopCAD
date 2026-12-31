FM1 R07 backplates — 3 mm; four exact native variants.

Use R07 filenames for the original sculpted R07 case; R07-Slot filenames
for the clean case without extra grip cuts. The outer dimensions agree,
but the actual contours differ slightly and are derived from the respective
native rear-bottom planar face, so the variants are separately authored.

SOLID: full continuous center closes the stock rear window at the flat
mating plane beneath the device. This was requested to reproduce the
stock-speaker effect the owner observed with the device sealed against
the desk. CAD establishes complete window coverage and substantial flat
contact, not an actual airtight seal or acoustic performance. Print
flatness, mounting pressure, material and actual speaker/feet geometry
need physical testing.

WINDOW: same original rear-window profile at mid-thickness, beveled on
both sides. All plates are 3 mm thick, with 0.6 mm edge chamfers and four
aligned 6.4 mm through corner mounts (0.6 mm chamfers, both ends). The
case's enclosed M4 fasteners are unchanged; only the existing corner
mounts are involved. Longer corner hardware may be needed. Port access
is above the mating plane and is unchanged.

Each STEP is one native valid solid. Both solid plates cover the whole
11,637.70884 mm² rear opening; both window plates cover zero of that
opening at the mating plane. All have zero nominal volume overlap when
aligned to the exact rear-bottom plane, and ~9,100–9,360 mm² contact.
Refer to individual validation reports for exact coverage and chamfer
measurements. The plates are exported flat, z=0..3, and in assembly the
top plane mates flush to the original rear bottom; no added gap.

Rebuild with Python, CadQuery 2.7, OCP 7.8:
python build_backplates.py --rear <matching rear STEP> --validation <matching validation.json> --label R07 --out backplates
Use --label R07-Slot and its rear shape for the slot-only variants.
python preview_backplates.py backplates
