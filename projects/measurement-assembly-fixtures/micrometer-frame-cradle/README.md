# Micrometer frame cradle

An open horizontal cradle with three removable rests under the rigid frame.
The measuring region stays open, while an exterior branch protects the sleeve
and thimble envelope. The spindle, anvil and thimble do not carry the instrument's
weight in the declared assembly. A micrometer's real frame may be curved or
asymmetric; this default is a measured-envelope starting point.

## Default envelope and parts

The nominal body is 166 × 73 × 26 mm. Three contact centres are (0, −41),
(−41, −18) and (+41, −18) mm. Each exported `frame-rest` is a removable
12 × 12 mm crown over an 8 × 10 mm locating foot. Print one `frame-cradle`
and three `frame-rest` pieces, all in their supplied base/foot-down orientation.
The rests seat on Z = 2.4 mm socket floors; their top contact plane is Z = 11.4 mm.

The generic frame envelope has 14 mm wide flat contact bands and 10 mm thickness.
The sensitive underside envelope drops 3 mm below the frame's contact face.
The sleeve/thimble envelope is 20 mm wide and reaches X = 104 mm. These figures
are explicitly assumed dimensions, not dimensions of any named micrometer.

## Instrument measurement checklist

- Lay the micrometer in the intended horizontal orientation without loading its
  spindle or anvil. Identify three stable patches on the rigid frame.
- Measure their contact-centre span, rear-contact distance, arm contact Y and
  local flat patch size. The default rectangular witness cannot establish fit
  on a curved underside; change the contact design if the real patches are not
  flat and coplanar.
- Measure maximum frame thickness and its complete outline around all three
  contacts. Check finger and ratchet projections as well as the main frame.
- Measure the lowest point of the spindle/anvil/sleeve relative to the frame
  contact plane. Set `sensitive_drop` from that real underside extent.
- Measure the thimble's farthest X end and half-width throughout the intended
  stored spindle positions. Include a lock lever, ratchet and any cable.
- Confirm that a vertical lift clears the walls and that the frame can be
  gripped directly without pulling on a precision surface.

`frame_contact_span`, `frame_back_y`, `arm_contact_y` and `frame_band_width`
define the support layout. `rest_rise` sets sensitive-part elevation. The guards
reject too little underside gap, undersized contact bands, poorly separated
contacts or excessive external dimensions.

## Print, fit and limitations

The structural floor is 5.4 mm, with 2.4 mm remaining below each 3 mm socket.
The locating clearance is 0.25 mm per side. Rests have sloped undersides and
print foot-down. The exterior guards are 5 mm thick; the sleeve route is open
above a low sill. Use the fit coupon before committing to the entire cradle.

The actual STEP check verifies full socket-floor seating and independent
downward/lifted witnesses. It checks a generic frame against all printed parts
and checks separate anvil, spindle and sleeve/thimble envelopes for positive
clearance. Actual STL probes measure the socket floors, openings and guards;
section tests inspect closed-feature ligaments and exposed horizontal faces.

Confirm three-point contact and sensitive-part gaps on the physical print before
storage. Do not tighten the spindle onto a printed feature to retain the tool.
Do not add unmodelled foam or adhesive underneath just one support. This object
has no metrology, calibration, transport-retention or drop-protection rating.

## Stability and physical loading

The instrument is supported by its rigid frame under gravity only. Confirm that
the actual centre of mass projects inside the three contact patches; a heavy
thimble or unusual frame can tip a tool despite adequate geometric clearance.
The declared frame and sensitive-part envelopes are clearance witnesses, not
a material-density or inertia model. Loaded balance and creep require a real
instrument and representative print. The guard toes are flush with the base;
this removes the tiny triangular exposed floor ledges found in the second
candidate without changing the instrument clearance envelope.
