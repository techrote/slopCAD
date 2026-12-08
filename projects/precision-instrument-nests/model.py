"""Precision Instrument Nests — editable CadQuery geometry, millimetres.

XY is the bed; +Z up, +Y rear. Every returned part rests at Z=0.
Defaults are explicit design envelopes, never manufacturer measurements.
"""
from __future__ import annotations
import cadquery as cq

VARIANTS = ["ruler-bridge-300","caliper-sled-150","brass-ruler-caddy","marking-flightdeck","fit-coupon"]
PRODUCT_VARIANTS = VARIANTS[:-1]

def require(ok, message):
    if not ok: raise ValueError(message)

def outline(length,width,corner):
    require(length>0 and width>0,"Positive footprint required")
    c=min(corner,length/3,width/3); x=length/2; y=width/2
    return [(-x+c,-y),(x-c,-y),(x,-y+c),(x,y-c),(x-c,y),(-x+c,y),(-x,y-c),(-x,-y+c)]

def prism(length,width,height,x=0,y=0,z=0,corner=0):
    require(height>0,"Positive extrusion required")
    wp=cq.Workplane("XY")
    wp=wp.polyline(outline(length,width,corner)).close() if corner else wp.rect(length,width)
    return wp.extrude(height).val().translate((x,y,z))

def case(length,width,height,bevel=.8):
    return cq.Workplane(obj=prism(length,width,height,corner=5)).edges(">Z").chamfer(bevel).val()

def cavity(length,width,floor,height,x=0,y=0,corner=2):
    return prism(length,width,height-floor+2,x,y,floor,corner)

def scoop(x,side_y,top,low,width,depth):
    """Open-topped trapezoidal recess; remaining material retreats upwards."""
    shoulder=min((top-low)*.55,width*.22)
    pts=[(-width/2+shoulder,low),(width/2-shoulder,low),(width/2,top+1),(-width/2,top+1)]
    return cq.Workplane("XZ").polyline(pts).close().extrude(depth,both=True).val().translate((x,side_y,0))

def support_seat(x,y,p):
    c=p["fit_clearance"]
    return prism(p["support_foot_x"]+2*c,p["support_foot_y"]+2*c,p["seat_depth"]+1,x,y,p["floor"]-p["seat_depth"],.8)

def support(p):
    """Free lifting rest with a <=45 degree underside loft, not abrupt shoulders."""
    # The foot bottoms on the closed socket floor. Its full locating depth
    # preserves the intended contact plane without a fictional floating gap.
    foot_h=p["seat_depth"]
    foot=prism(p["support_foot_x"],p["support_foot_y"],foot_h,corner=.8)
    ramp_h=max((p["support_length"]-p["support_foot_x"])/2,(p["support_width"]-p["support_foot_y"])/2)
    require(ramp_h>0 and p["support_rise"]>=ramp_h,"Support rise too short for printable underside ramp")
    ramp=(cq.Workplane("XY",origin=(0,0,foot_h))
          .polyline(outline(p["support_foot_x"],p["support_foot_y"],.8)).close()
          .workplane(offset=ramp_h)
          .polyline(outline(p["support_length"],p["support_width"],1.8)).close().loft(ruled=True).val())
    shape=foot.fuse(ramp)
    if p["support_rise"]>ramp_h+1e-6:
        shape=shape.fuse(prism(p["support_length"],p["support_width"],p["support_rise"]-ramp_h,z=foot_h+ramp_h,corner=1.8))
    return shape.clean()

def part(name,shape,role,**metadata):
    require(shape.isValid(),f"Invalid CAD: {name}")
    require(len(shape.Solids())==1 and shape.Volume()>0,f"Expected one positive solid: {name}")
    require(abs(shape.BoundingBox().zmin)<1e-6,f"Part must sit at Z=0: {name}")
    return {"name":name,"shape":shape,"metadata":{
        "role":role,"units":"mm","print_orientation":"Supplied orientation, flat base at Z=0, +Z up",
        "physical_fit":"UNTESTED; measure actual instrument and print the fit coupon",
        "support_policy":"No internal support intended; actual slicer inspection remains required",
        **metadata},"features":[]}

def guard(p):
    require("seat_z_clearance" not in p,"seat_z_clearance is obsolete: feet rest on socket floors; use seat_depth and fit_clearance")
    require(p["floor"]>=3.2,"Tray floor must be >=3.2 mm")
    require(p["wall"]>=3.2,"Nominal shell must be >=3.2 mm")
    require(0<=p["top_bevel"]<=p["wall"]-2.4,"Rim after bevel must be >=2.4 mm")
    require(p["height"]>p["floor"]+6,"Well too shallow")
    if "seat_depth" in p:
        require(p["floor"]-p["seat_depth"]>=1.8,"Socket floor below 1.8 mm")
        require(p["seat_depth"]>=1.2,"Support locating depth must be at least 1.2 mm")
        require(.1<=p["fit_clearance"]<=.7,"Fit clearance outside supported coupon range")
        require(p["support_length"]>=p["support_foot_x"]+3,"Narrow support shoulder")
        require(p["support_width"]>=p["support_foot_y"]+3,"Narrow support shoulder")

def bowtie(length,width,throat):
    a=length/2; b=width/2; t=throat/2
    return [(-a,-b),(0,-t),(a,-b),(a,b),(0,t),(-a,b)]

def ruler_bridge(p):
    guard(p)
    length=p["ruler_length"]+2*p["end_clearance"]+2*p["wall"]
    width=p["width"]; top=p["height"]
    fw=p["ruler_width"]+2*p["side_clearance"]; rw=p["small_ruler_width"]+2*p["side_clearance"]
    fy=-p["spine_width"]/2-fw/2; ry=p["spine_width"]/2+rw/2
    front_wall=width/2+fy-fw/2; rear_wall=width/2-ry-rw/2
    # The lanes have unequal widths about the central spine. Checking only
    # their sum can silently leave one exterior wall too thin.
    require(min(front_wall,rear_wall)>=p["wall"]-1e-8,"Ruler lanes leave an inadequate exterior wall")
    require(p["support_width"]<=fw-2,"Saddle too wide for ruler lane")
    require(.2<=p["support_fraction"]<=.43,"Unsupported ruler span")
    require(p["floor"]+p["support_rise"]+p["ruler_thickness"]<top,"Ruler extends above protective rim")
    body=case(length,width,top,p["top_bevel"]).cut(cavity(p["ruler_length"]+2*p["end_clearance"],fw,p["floor"],top,y=fy))
    rear_start=-length/2+p["wall"]; rear_l=p["small_ruler_length"]+2*p["end_clearance"]
    require(rear_l<(length-2*p["wall"])*.6,"Short-rule lane leaves no accessory volume")
    body=body.cut(cavity(rear_l,rw,p["floor"],top,x=rear_start+rear_l/2,y=ry))
    start=rear_start+rear_l+p["wall"]; end=length/2-p["wall"]; bin_l=(end-start-p["wall"])/2
    require(bin_l>=35,"Accessory wells too short")
    for x in (start+bin_l/2,start+1.5*bin_l+p["wall"]):
        body=body.cut(cavity(bin_l,rw,p["floor"],top,x=x,y=ry))
    for x in (-p["ruler_length"]*.2,p["ruler_length"]*.2):
        body=body.cut(scoop(x,-width/2,top,p["floor"]+1.8,38,front_wall+4))
    body=body.cut(scoop(rear_start+rear_l/2,width/2,top,p["floor"]+1.8,38,rear_wall+4))
    # Short-rule supports are integral to avoid a deep, ungraspable channel.
    for fraction in (.22,.78):
        body=body.fuse(prism(p["support_length"],rw+.2,p["short_ruler_rise"]+.05,
                            x=rear_start+rear_l*fraction,y=ry,z=p["floor"]-.05))
    sx=p["ruler_length"]*p["support_fraction"]
    for x in (-sx,sx): body=body.cut(support_seat(x,fy,p))
    require(p["key_width"]+2*p["fit_clearance"]+4.8<=p["spine_width"],"Key leaves narrow spine walls")
    require(3<=p["key_throat"]<p["key_width"],"Key throat must be robust and narrower than ends")
    profile=bowtie(p["key_length"],p["key_width"],p["key_throat"])
    key=cq.Workplane("XY").polyline(profile).close().extrude(p["key_height"]).val()
    cut=(cq.Workplane("XY").polyline(profile).close().offset2D(p["fit_clearance"])
         .extrude(p["key_height"]+p["key_z_clearance"]+1).val()
         .translate((0,0,top-p["key_height"]-p["key_z_clearance"])))
    body=body.cut(cut).clean()
    left=body.intersect(prism(length/2+1,width+4,top+2,x=-length/4-.5)).clean()
    right=body.intersect(prism(length/2+1,width+4,top+2,x=length/4+.5)).clean()
    meta={"design_envelope_mm":[length,width,top],"ruler_support_centres_mm":[[-sx,fy],[sx,fy]],
          "ruler_seating_z_mm":p["floor"]+p["support_rise"],"instrument_envelope_is_assumed":True,
          "join":"Place halves together, then lower bowtie spline; alignment only, never lift the assembled tray by this key"}
    return [part("left-tray",left,"Long ruler landing, raised short-rule rests and left seam-key socket",**meta),
            part("right-tray",right,"Long ruler landing, two accessory wells and right seam-key socket",**meta),
            part("seam-key",key,"Drop-in alignment spline",quantity=1,assembly_translate_mm=[0,0,top-p["key_height"]-p["key_z_clearance"]]),
            part("ruler-saddle",support(p),"Removable, unloaded long-rule rest; print two",quantity=2,
                 assembly_centres_xy_mm=[[-sx,fy],[sx,fy]],assembly_z_mm=p["floor"]-p["seat_depth"])]

def caliper_sled(p):
    guard(p)
    length=p["instrument_length"]+2*p["end_clearance"]+2*p["wall"]
    width=p["instrument_width"]+2*p["side_clearance"]+2*p["wall"]
    il=length-2*p["wall"]; iw=width-2*p["wall"]
    require(p["support_rise"]-p["underside_drop"]>=p["underside_clearance"],"Jaw/slider could touch floor")
    require(p["floor"]+p["support_rise"]+p["instrument_thickness"]<=p["height"]+p["allowed_protrusion"],"Instrument too thick")
    require(abs(p["beam_y"])+p["support_width"]/2<iw/2-2,"Support outside bay")
    require(len(p["selected_seats_x"])==2 and abs(p["selected_seats_x"][0]-p["selected_seats_x"][1])>=45,"Need two separated supports")
    require(all(x in p["seat_positions_x"] for x in p["selected_seats_x"]),"Selected support is not a seat")
    body=case(length,width,p["height"],p["top_bevel"]).cut(cavity(il,iw,p["floor"],p["height"],corner=4))
    for x in p["seat_positions_x"]:
        require(abs(x)+p["support_length"]/2<il/2-3,"Seat outside well")
        body=body.cut(support_seat(x,p["beam_y"],p))
    for y in (-width/2,width/2): body=body.cut(scoop(p["grasp_x"],y,p["height"],p["floor"]+3,56,p["wall"]+4.6))
    return [part("caliper-tray",body.clean(),"Horizontal caliper tray with protective end walls and selectable unloaded beam rests",
                 design_envelope_mm=[length,width,p["height"]],seat_positions_x_mm=p["seat_positions_x"],
                 support_contact_z_mm=p["floor"]+p["support_rise"],instrument_envelope_is_assumed=True,
                 minimum_assumed_underbody_gap_mm=p["support_rise"]-p["underside_drop"],
                 insertion="Lower vertically; lift by the solid beam/body through the opposed hand openings, never by jaws"),
            part("beam-saddle",support(p),"Freely lifting beam rest; print two clear of slider and jaws",quantity=2,
                 assembly_centres_xy_mm=[[x,p["beam_y"]] for x in p["selected_seats_x"]],
                 assembly_z_mm=p["floor"]-p["seat_depth"])]

def brass_caddy(p):
    guard(p)
    length=p["length"]; width=p["width"]; top=p["height"]; half=length/2-p["wall"]
    rw=p["ruler_width"]+2*p["side_clearance"]; ry=p["ruler_y"]
    cw=p["caliper_width"]+2*p["side_clearance"]; cl=p["caliper_length"]+2*p["end_clearance"]
    cx=-half+cl/2; cy=p["caliper_y"]
    cup_x=half-p["cup_outer_length"]/2-p["cup_fit_clearance"]
    require(p["ruler_length"]+2*p["end_clearance"]<=2*half,"Ruler too long")
    require(cx+cl/2+p["wall"]<=cup_x-p["cup_outer_length"]/2-p["cup_fit_clearance"],"Caliper and cup collide")
    require(ry+rw/2+p["wall"]<=p["scribe_y"]-p["scribe_width"]/2,"Ruler/scribe separator too thin")
    require(p["scribe_y"]+p["scribe_width"]/2+p["wall"]<=cy-cw/2,"Scribe/caliper separator too thin")
    require(cy+cw/2<=width/2-p["wall"] and ry-rw/2>=-width/2+p["wall"],"Bay exceeds shell")
    require(p["cup_wall"]>=2.4 and p["cup_floor"]>=2.4,"Cup below family shell minimum")
    body=case(length,width,top,p["top_bevel"])
    body=body.cut(cavity(p["ruler_length"]+2*p["end_clearance"],rw,p["floor"],top,y=ry))
    body=body.cut(cavity(cl,cw,p["floor"],top,x=cx,y=cy,corner=3))
    body=body.cut(cavity(p["scribe_length"],p["scribe_width"],p["floor"]+1.5,top,y=p["scribe_y"]))
    c=p["cup_fit_clearance"]
    body=body.cut(cavity(p["cup_outer_length"]+2*c,p["cup_outer_width"]+2*c,p["floor"],top,x=cup_x,y=cy,corner=2.5))
    body=body.cut(scoop(0,-width/2,top,p["floor"]+2,44,width/2+ry-rw/2+1))
    body=body.cut(scoop(cx,width/2,top,p["floor"]+2.5,42,width/2-cy-cw/2+3))
    # Integral broad rule rests keep the thin instrument above its hand recess.
    for x in (-p["ruler_length"]*.32,p["ruler_length"]*.32):
        body=body.fuse(prism(p["support_length"],rw+.2,p["ruler_rise"]+.05,x,ry,p["floor"]-.05))
    for x in p["saddle_positions_x"]:
        require(cx-cl/2+p["support_length"]/2+2<x<cx+cl/2-p["support_length"]/2-2,"Brass support outside well")
        body=body.cut(support_seat(x,p["beam_y"],p))
    cup_h=top-p["floor"]+p["cup_lift_rim"]
    cup=prism(p["cup_outer_length"],p["cup_outer_width"],cup_h,corner=2.5)
    cup=cup.cut(cavity(p["cup_outer_length"]-2*p["cup_wall"],p["cup_outer_width"]-2*p["cup_wall"],p["cup_floor"],cup_h,corner=1)).clean()
    require(p["support_rise"]-p["underside_drop"]>=1.5,"Brass head could touch floor")
    return [part("caddy-body",body.clean(),"Small caliper, raised short ruler, scribe and lift-out parts cup in independent horizontal bays",
                 design_envelope_mm=[length,width,top],instrument_envelope_is_assumed=True,
                 support_contact_z_mm=p["floor"]+p["support_rise"],ruler_contact_z_mm=p["floor"]+p["ruler_rise"],
                 minimum_assumed_underbody_gap_mm=p["support_rise"]-p["underside_drop"]),
            part("brass-saddle",support(p),"Unloaded rest for measured nonmoving portions of a small caliper; print two",quantity=2,
                 assembly_centres_xy_mm=[[x,p["beam_y"]] for x in p["saddle_positions_x"]],
                 assembly_z_mm=p["floor"]-p["seat_depth"]),
            part("parts-cup",cup,"Lift-out sorting cup; raised rim provides finger purchase",quantity=1,
                 assembly_translate_mm=[cup_x,cy,p["floor"]],cup_fit_clearance_each_side_mm=c)]

def marking_deck(p):
    guard(p)
    length=p["length"]; width=p["width"]; top=p["height"]
    il=length-2*p["wall"]; iw=width-2*p["wall"]
    require(len(p["groove_diameters"])==len(p["lane_centres_y"]),"One diameter per lane required")
    require(max(p["groove_diameters"])/2+p["radial_clearance"]+p["minimum_tip_clearance"]<=p["axis_height"]-p["floor"],"Large tool could hit floor")
    require(p["axis_height"]<top-3,"Protective rim must exceed tool axes")
    for y,d in zip(p["lane_centres_y"],p["groove_diameters"]):
        require(abs(y)+d/2+p["radial_clearance"]+3.2<iw/2,"Groove near sidewall")
    for i in range(len(p["lane_centres_y"])-1):
        web=p["lane_centres_y"][i+1]-p["lane_centres_y"][i]-(p["groove_diameters"][i]+p["groove_diameters"][i+1])/2-2*p["radial_clearance"]
        require(web>=4,"Grooved support ligament below 4 mm")
    body=case(length,width,top,p["top_bevel"]).cut(cavity(il,iw,p["floor"],top,corner=4))
    for x in p["crossbar_positions_x"]:
        beam=prism(p["crossbar_length"],iw+1,p["axis_height"]-p["floor"]+.1,x=x,z=p["floor"]-.1)
        for y,d in zip(p["lane_centres_y"],p["groove_diameters"]):
            cutter=cq.Solid.makeCylinder(d/2+p["radial_clearance"],p["crossbar_length"]+2,cq.Vector(x-p["crossbar_length"]/2-1,y,p["axis_height"]),cq.Vector(1,0,0))
            beam=beam.cut(cutter)
        body=body.fuse(beam)
    start=max(p["crossbar_positions_x"])+p["crossbar_length"]/2+6; end=il/2
    for a,b in zip(p["lane_centres_y"],p["lane_centres_y"][1:]):
        body=body.fuse(prism(end-start,p["tip_divider"],p["tip_divider_height"],x=(start+end)/2,y=(a+b)/2,z=p["floor"]-.05))
    for y in (-width/2,width/2): body=body.cut(scoop(p["grasp_x"],y,top,p["floor"]+1.8,p["grasp_width"],p["wall"]+3.6))
    return [part("marking-deck",body.clean(),"Horizontal marking shafts on grooved crossbars, open protected tip wells and opposed hand access",
                 design_envelope_mm=[length,width,top],groove_diameters_mm=p["groove_diameters"],
                 groove_clearance_radial_mm=p["radial_clearance"],lane_centres_y_mm=p["lane_centres_y"],
                 crossbar_positions_x_mm=p["crossbar_positions_x"],
                 settled_shaft_axes_z_mm=p["axis_height"]-p["radial_clearance"],
                 longest_assumed_tool_mm=il-2*p["tool_end_clearance"],
                 minimum_assumed_tip_gap_mm=p["axis_height"]-p["radial_clearance"]-max(p["groove_diameters"])/2-p["floor"],
                 loading="Lay shafts across both supports; point towards +X, short of the end wall. Shorter tools need crossbar repositioning.")]

def fit_coupon(p):
    guard(p)
    length=26*len(p["coupon_clearances"])+10
    tray=case(length,42,p["height"],p["top_bevel"])
    for i,c in enumerate(p["coupon_clearances"]):
        x=-length/2+18+i*26
        tray=tray.cut(cavity(21,34,p["floor"],p["height"],x=x))
        tray=tray.cut(support_seat(x,0,{**p,"fit_clearance":c}))
    return [part("seat-coupon",tray.clean(),"Support-fit seats; clearance increases left to right",clearance_each_side_mm=p["coupon_clearances"],quantity=1),
            part("test-saddle",support(p),"Actual printable sloped-crown support for fit testing",quantity=1)]

def build(variant,params):
    functions={"ruler-bridge-300":ruler_bridge,"caliper-sled-150":caliper_sled,"brass-ruler-caddy":brass_caddy,"marking-flightdeck":marking_deck,"fit-coupon":fit_coupon}
    require(variant in functions,f"Unknown variant: {variant}")
    return functions[variant](params)

def validate_exports(variant,params,directory):
    import importlib.util
    from pathlib import Path
    spec=importlib.util.spec_from_file_location("precision_nests_verification",Path(__file__).with_name("verification.py"))
    module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    return module.run(variant,params,Path(directory))
