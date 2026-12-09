"""Four distinct stationary tool-handling mechanisms; millimetres, +Y rear.

The tool envelopes are editable measurement assumptions, not manufacturer CAD.
Independent verification lives in verification.py and reads only exported files.
"""
from __future__ import annotations
import importlib.util
import copy
import math
from pathlib import Path
import cadquery as cq

VARIANTS = ["graduated-spanner-gallery", "t-handle-suspension-dock",
            "turntable-collet-carousel", "indexed-file-guard", "mechanism-fit-coupons"]
PRODUCT_VARIANTS = VARIANTS[:4]
IDENTITY = {"rotate_xyz_deg":[0,0,0], "translate_mm":[0,0,0]}

def require(ok, message):
    if not ok: raise ValueError(message)

def block(w,d,h,x=0,y=0,z=0):
    require(min(w,d,h)>0,"Nonpositive construction dimension")
    return cq.Workplane("XY").box(w,d,h,centered=(True,True,False)).translate((x,y,z)).val()

def prism(points,h,z=0):
    return cq.Workplane("XY").polyline(points).close().extrude(h).translate((0,0,z)).val()

def clipped(w,d,c=4):
    require(0<c<min(w,d)/3,"Corner clip consumes footprint")
    x,y=w/2,d/2
    return [(-x+c,-y),(x-c,-y),(x,-y+c),(x,y-c),(x-c,y),(-x+c,y),(-x,y-c),(-x,-y+c)]

def cylinder(d,h,x=0,y=0,z=0):
    return cq.Solid.makeCylinder(d/2,h,cq.Vector(x,y,z))

def rect_loft(w1,d1,z1,w2,d2,z2,x=0,y=0):
    wires=[]
    for w,d,z in ((w1,d1,z1),(w2,d2,z2)):
        wires.append(cq.Wire.makePolygon([cq.Vector(x+a*w/2,y+b*d/2,z)
                for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))],close=True))
    return cq.Solid.makeLoft(wires,ruled=True)

def part(name,shape,title,poses=None,features=None,**meta):
    poses=copy.deepcopy(poses if poses is not None else [IDENTITY])
    return {"name":name,"shape":shape.clean(),"features":features or [],"metadata":{
        "title":title,"units":"mm","quantity":len(poses),"assembly_poses":poses,
        "print_orientation":"As exported: planar base face on Z=0",
        "physical_status":"UNPRINTED / Experimental / Draft / HOLD",
        "minimum_exposed_feature_mm":1.3,
        "design_load_assumption":"Stationary storage and gentle manual operation; no carrying, drive torque or load rating",
        **meta}}

def spanner_gallery(p):
    tools=p["spanners"];pitch=p["lane_pitch_mm"];floor=p["floor_mm"]
    require(len(tools)>=3,"Spanner gallery requires at least three measured envelopes")
    require(floor>=4 and p["cheek_mm"]>=3.2,"Spanner structural floor or cheeks too thin")
    require(p["frame_rail_mm"]>=6,"Spanner window frame below 6 mm")
    require(min(t["seat_z_mm"] for t in tools)>=floor+6,"Spanner supports leave insufficient lift space")
    width=(len(tools)-1)*pitch+max(t["head_width_mm"] for t in tools)+2*p["end_margin_mm"]
    depth=max(t["length_mm"] for t in tools)+2*p["end_margin_mm"]
    require(max(width,depth)<=238,"Spanner gallery exceeds admitted printable envelope")
    shape=prism(clipped(width,depth,6),floor);features=[]
    for i,t in enumerate(tools):
        x=(i-(len(tools)-1)/2)*pitch
        require(t["head_width_mm"]+p["minimum_finger_gap_mm"]<=pitch,"Spanner head envelopes lose finger clearance")
        require(t["head_length_mm"]*2<t["length_mm"]*.55,"Spanner head envelope consumes support waist")
        require(t["head_width_mm"]>=t["waist_width_mm"]>3,"Invalid spanner waist/head envelope")
        span=t["length_mm"]*p["support_span_fraction"]
        require(span/2+p["land_depth_mm"]/2<t["length_mm"]/2-t["head_length_mm"],"Spanner support reaches measuring or jaw head envelope")
        inside=t["waist_width_mm"]+2*p["waist_clearance_mm"]
        outside=inside+2*p["cheek_mm"]
        for y in (-span/2,span/2):
            shape=shape.fuse(block(outside,p["land_depth_mm"],t["seat_z_mm"]-floor,x,y,floor))
            for sign in (-1,1):
                shape=shape.fuse(block(p["cheek_mm"],p["land_depth_mm"],p["cheek_height_mm"],
                    x+sign*(inside+p["cheek_mm"])/2,y,t["seat_z_mm"]))
        gap_y=span-p["land_depth_mm"]-2*p["frame_rail_mm"]
        gap_x=min(p["finger_window_width_mm"],pitch-2*p["frame_rail_mm"])
        require(min(gap_y,gap_x)>=18,"Spanner finger window is not useful")
        shape=shape.cut(prism(clipped(gap_x,gap_y,3),floor+2,-1).translate((x,0,0)))
        features.append({"kind":"spanner","index":i,"centre_x_mm":x,"support_span_mm":span,
            "support_y_mm":[-span/2,span/2],"slot_width_mm":inside,"land_depth_mm":p["land_depth_mm"],
            "finger_window_mm":[gap_x,gap_y],**t})
    return [part("spanner-gallery",shape,"Graduated horizontal spanner gallery",features=features,
        structural_targets_mm={"floor":floor,"cheeks":p["cheek_mm"],"window_frame":p["frame_rail_mm"]},
        critical_z_mm=[0,floor,*[t["seat_z_mm"] for t in tools],*[t["seat_z_mm"]+p["cheek_height_mm"] for t in tools]],
        handling="Support measured noncritical waist patches. Lift through the open windows; jaws, ring heads and faces remain clear of the floor.",
        support_assumption="No supports intended in the exported base-down orientation.")]

def upright_profile(p,short=False):
    a=p["root_width_mm"]/2;b=p["shoulder_width_mm"]/2;c=p["upper_shoulder_mm"]/2;t=p["tongue_width_mm"]/2
    root=p["root_depth_mm"];seat=p["upper_seat_y_mm"];height=p["upright_length_mm"]
    if short: return [(-a,0),(a,0),(a,root),(b,root),(b,root+8),(-b,root+8),(-b,root),(-a,root)]
    return [(-a,0),(a,0),(a,root),(b,root),(b,root+10),(c,seat-20),
            (c,seat),(t,seat),(t,height),(-t,height),(-t,seat),(-c,seat),
            (-c,seat-20),(-b,root+10),(-b,root),(-a,root)]

def t_dock(p):
    floor=p["floor_mm"];g=p["fit_clearance_mm"];thick=p["upright_thickness_mm"]
    require(floor>=6 and thick>=8 and p["bridge_mm"]>=6.4,"Suspension frame below structural minimum")
    require(.25<=g<=.6,"Suspension fit allowance outside coupon range")
    require(p["upper_shoulder_mm"]-p["tongue_width_mm"]-2*g>=8,"Suspension shoulder bearing too narrow")
    require(p["root_depth_mm"]>=12 and p["root_width_mm"]>=24,"Suspension root too small")
    base=prism(clipped(p["base_width_mm"],p["base_depth_mm"],6),floor)
    base=base.cut(prism(clipped(p["base_window_width_mm"],p["base_window_depth_mm"],6),floor+2,-1))
    receiver_z=floor+p["root_depth_mm"]
    for x in (-p["upright_x_mm"],p["upright_x_mm"]):
        outerw=p["root_width_mm"]+2*g+2*p["receiver_wall_mm"]
        outerd=thick+2*g+2*p["receiver_wall_mm"]
        require(abs(x)+outerw/2<=p["base_width_mm"]/2-3,"Suspension receiver exceeds base perimeter")
        require(abs(x)-outerw/2>=p["base_window_width_mm"]/2+3.2,"Suspension receiver meets base window")
        receiver=block(outerw,outerd,p["root_depth_mm"],x,0,floor)
        receiver=receiver.cut(block(p["root_width_mm"]+2*g,thick+2*g,p["root_depth_mm"]+1,x,0,floor))
        base=base.fuse(receiver)
    upright=prism(upright_profile(p),thick)
    opening=[(-5,p["root_depth_mm"]+28),(5,p["root_depth_mm"]+28),(5,p["upper_seat_y_mm"]-34),
             (0,p["upper_seat_y_mm"]-29),(-5,p["upper_seat_y_mm"]-34)]
    upright=upright.cut(prism(opening,thick+2,-1))
    bridge=prism(clipped(p["bridge_width_mm"],p["bridge_depth_mm"],4),p["bridge_mm"])
    for x in (-p["upright_x_mm"],p["upright_x_mm"]):
        bridge=bridge.cut(block(p["tongue_width_mm"]+2*g,thick+2*g,p["bridge_mm"]+2,x,0,-1))
    features=[];top=floor+p["upper_seat_y_mm"]+p["bridge_mm"]
    for i,t in enumerate(p["drivers"]):
        x=(i-(len(p["drivers"])-1)/2)*p["driver_pitch_mm"]
        slot=t["stem_diameter_mm"]+p["stem_total_clearance_mm"]
        require(t["handle_length_mm"]+p["minimum_handle_gap_mm"]<=p["driver_pitch_mm"],"T-handle envelopes lose hand access")
        require(p["bridge_depth_mm"]/2-slot/2>=9,"Suspension rear bridge too narrow")
        axis=top+t["handle_diameter_mm"]/2
        require(axis-t["stem_length_mm"]>=floor+p["minimum_tip_gap_mm"],"T-handle stem reaches base or desktop")
        cut=block(slot,p["bridge_depth_mm"]/2+1,p["bridge_mm"]+2,x,-p["bridge_depth_mm"]/4-.5,-1)
        cut=cut.fuse(cylinder(slot,p["bridge_mm"]+2,x,0,-1));bridge=bridge.cut(cut)
        features.append({"kind":"t_handle","index":i,"centre_x_mm":x,"slot_width_mm":slot,
            "handle_axis_z_mm":axis,"bridge_top_z_mm":top,**t})
    uprights=[{"rotate_xyz_deg":[90,0,0],"translate_mm":[x,thick/2,floor]}
              for x in (-p["upright_x_mm"],p["upright_x_mm"])]
    return [part("suspension-base",base,"Broad open suspension base",critical_z_mm=[0,floor,receiver_z],
        structural_targets_mm={"floor":floor,"receiver_wall":p["receiver_wall_mm"]},
        root_socket_mm=[p["root_width_mm"]+2*g,thick+2*g,p["root_depth_mm"]],
        root_bearing_z_mm=floor),
        part("suspension-upright",upright,"Flat-printed trussed suspension upright",poses=uprights,
            critical_z_mm=[0,thick],print_orientation="Print flat as exported; rotate X90 for assembly.",
            root_mm=[p["root_width_mm"],thick,p["root_depth_mm"]],upper_shoulder_assembly_z_mm=floor+p["upper_seat_y_mm"],
            handling="Insert the two uprights fully into their separate base sockets before seating the bridge."),
        part("suspension-bridge",bridge,"Open-loading cross-handle suspension bridge",features=features,
            poses=[{"rotate_xyz_deg":[0,0,0],"translate_mm":[0,0,floor+p["upper_seat_y_mm"]]}],
            critical_z_mm=[0,p["bridge_mm"]],
            shoulder_contact_width_each_upright_mm=p["upper_shoulder_mm"]-p["tongue_width_mm"]-2*g,
            handling="Cross-handles bear on the bridge while stems hang clear. Lift the handle, then withdraw forwards through its open throat. No clamp pressure on stems.",
            support_assumption="All three printable part types use broad flat faces; supports are not intended.")]

def hex_prism(af,h,z=0):
    radius=af/math.sqrt(3)
    return prism([(radius*math.cos(math.radians(30+60*i)),radius*math.sin(math.radians(30+60*i))) for i in range(6)],h,z)

def carousel(p,section=False):
    floor=p["base_floor_mm"];seat=floor+p["bearing_rise_mm"];pin_top=p["spindle_top_mm"]
    require(floor>=6 and p["rotor_mm"]>=6,"Carousel floor or rotor below structural minimum")
    require(p["pocket_floor_mm"]>=3.2 and p["cap_mm"]>=3.2,"Carousel pocket floor or cap too thin")
    require(p["spindle_diameter_mm"]>=14,"Carousel spindle too slender")
    require(.25<=p["spindle_radial_clearance_mm"]<=.6,"Carousel spindle allowance outside coupon range")
    require(p["bearing_outer_diameter_mm"]-p["bearing_inner_diameter_mm"]>=12,"Carousel thrust annulus too narrow")
    require(p["nut_af_mm"]-p["bolt_hole_mm"]>=2.6,"Carousel nut backing rim below exposed-face requirement")
    require(floor-p["nut_depth_mm"]>=2.4,"Carousel nut backing below structural minimum")
    require(pin_top-(seat+p["hub_height_mm"])>=p["minimum_axial_float_mm"],"Carousel retaining cap pinches the rotating hub")
    base_d=p["bearing_outer_diameter_mm"]+10 if section else p["base_diameter_mm"]
    base=cylinder(base_d,floor)
    ring=cylinder(p["bearing_outer_diameter_mm"],p["bearing_rise_mm"],z=floor).cut(cylinder(p["bearing_inner_diameter_mm"],p["bearing_rise_mm"]+2,z=floor-1))
    base=base.fuse(ring).fuse(cylinder(p["spindle_diameter_mm"],pin_top-floor,z=floor))
    base=base.cut(cylinder(p["bolt_hole_mm"],pin_top+2,z=-1)).cut(hex_prism(p["nut_af_mm"],p["nut_depth_mm"]+.01,-.01))
    rotor_d=p["bearing_outer_diameter_mm"] if section else p["rotor_diameter_mm"]
    rotor=cylinder(rotor_d,p["rotor_mm"])
    rotor=rotor.fuse(cylinder(p["hub_diameter_mm"],p["hub_height_mm"]))
    hole=p["spindle_diameter_mm"]+2*p["spindle_radial_clearance_mm"]
    rotor=rotor.cut(cylinder(hole,p["hub_height_mm"]+2,z=-1))
    features=[]
    if not section:
        for i,t in enumerate(p["collets"]):
            angle=360*i/len(p["collets"]);rad=math.radians(angle);x=p["seat_radius_mm"]*math.cos(rad);y=p["seat_radius_mm"]*math.sin(rad)
            bore=t["stem_diameter_mm"]+p["stem_total_clearance_mm"];outer=t["flange_diameter_mm"]+2*p["seat_edge_mm"]
            require((t["flange_diameter_mm"]-bore)/2>=2.4,"Collet flange lacks measured noncritical bearing rim")
            require((outer-bore)/2>=3.2,"Carousel pod wall too thin")
            require(t["stem_length_mm"]<=p["pod_top_mm"]-p["pocket_floor_mm"]-2,"Collet stem bottoms in pocket")
            require(p["seat_radius_mm"]+outer/2<=p["rotor_diameter_mm"]/2-5,"Carousel pocket reaches rotor exterior")
            require(p["seat_radius_mm"]-max(t["body_diameter_mm"],outer)/2>=p["cap_diameter_mm"]/2+5,"Collet envelope collides with central retention cap")
            rotor=rotor.fuse(cylinder(outer,p["pod_top_mm"]-p["rotor_mm"],x,y,p["rotor_mm"]))
            rotor=rotor.cut(cylinder(bore,p["pod_top_mm"]+2,x,y,p["pocket_floor_mm"]))
            features.append({"kind":"collet","index":i,"angle_deg":angle,"centre_xy_mm":[x,y],
                "pocket_diameter_mm":bore,"seat_outer_diameter_mm":outer,"seat_z_mm":p["pod_top_mm"],**t})
        for i in range(len(p["collets"])):
            rad=math.radians(360*(i+.5)/len(p["collets"]))
            rotor=rotor.cut(cylinder(p["finger_scallop_diameter_mm"],p["rotor_mm"]+2,
                (p["rotor_diameter_mm"]/2+4)*math.cos(rad),(p["rotor_diameter_mm"]/2+4)*math.sin(rad),-1))
        for i,a in enumerate(features):
            for b in features[i+1:]:
                require(math.dist(a["centre_xy_mm"],b["centre_xy_mm"])-(a["body_diameter_mm"]+b["body_diameter_mm"])/2>=p["minimum_collet_gap_mm"],"Neighbouring collet envelopes collide or lose access")
    cap=cylinder(p["cap_diameter_mm"],p["cap_mm"]).cut(cylinder(p["bolt_hole_mm"],p["cap_mm"]+2,z=-1))
    prefix="coupon-" if section else ""
    rows=[part(prefix+"carousel-base",base,"Thrust-ring base and hollow spindle",critical_z_mm=[0,p["nut_depth_mm"],floor,seat,pin_top],
        thrust_bearing_mm={"outer_diameter":p["bearing_outer_diameter_mm"],"inner_diameter":p["bearing_inner_diameter_mm"],"z":seat},
        spindle_mm={"diameter":p["spindle_diameter_mm"],"top_z":pin_top},
        support_policy="Inspect the underside nut-pocket backing roof at the declared nut depth. Automatic local support, if generated, is accessible through the open underside hex recess and through-bore before inserting hardware. Print the actual carousel-base coupon first in this same orientation.",
        handling="Install the measured metal nut from the underside before fitting the rotor. The spindle locates radially; the separate annulus carries the thrust load."),
        part(prefix+"carousel-rotor",rotor,"Rotating shoulder-supported collet carrier",features=features,
            poses=[{"rotate_xyz_deg":[0,0,0],"translate_mm":[0,0,seat]}],critical_z_mm=([0,p["rotor_mm"],p["hub_height_mm"]] if section else [0,p["pocket_floor_mm"],p["rotor_mm"],p["hub_height_mm"],p["pod_top_mm"]]),
            radial_running_clearance_mm=p["spindle_radial_clearance_mm"],axial_float_mm=pin_top-seat-p["hub_height_mm"],
            handling="Measure the noncritical collet flange and body. Rotate by the outer scalloped rim; do not apply tightening torque to stored collets."),
        part(prefix+"retaining-cap",cap,"Screw-retained spindle cap",poses=[{"rotate_xyz_deg":[0,0,0],"translate_mm":[0,0,pin_top]}],
            critical_z_mm=[0,p["cap_mm"]],required_measured_hardware=p["hardware"],
            handling="Use the measured metal screw and nut. The cap seats on the spindle, leaving deliberate axial float above the rotor; it limits lift without clamping the rotor.")]
    for r in rows:r["metadata"]["coupon"]=section
    return rows

def guard_dimensions(p):
    iw=p["blade_width_mm"]+2*p["blade_clearance_mm"];id_=p["blade_thickness_mm"]+2*p["blade_clearance_mm"]
    wall=p["wall_mm"];mainw=iw+2*wall;depth=id_+2*wall;spine=p["key_spine_mm"]
    return {"iw":iw,"id":id_,"mainw":mainw,"depth":depth,"width":mainw+spine,"cx":spine/2,
            "key_x":mainw/2+spine/2,"outer_width":mainw+spine+2*p["fit_clearance_mm"]+2*wall,
            "outer_depth":depth+2*p["fit_clearance_mm"]+2*wall}

def guard_key(p):
    d=guard_dimensions(p);length=d["outer_depth"]+2*p["key_end_allowance_mm"]
    stem=block(p["key_width_mm"],length,p["key_height_mm"])
    back=-d["outer_depth"]/2-p["fit_clearance_mm"]
    head=block(p["key_head_width_mm"],p["key_head_depth_mm"],p["key_height_mm"],0,back-p["key_head_depth_mm"]/2)
    stem=stem.fuse(head)
    return stem

def file_guard(p,coupon=False):
    d=guard_dimensions(p);wall=p["wall_mm"];gap=p["fit_clearance_mm"]
    require(wall>=3.2 and p["outer_floor_mm"]>=6,"File guard wall or floor below structural minimum")
    require(.25<=gap<=.6,"File guard fit allowance outside coupon range")
    require(p["key_spine_mm"]>=p["key_width_mm"]+2*p["key_side_clearance_mm"]+6.4,"File guard key spine leaves thin side material")
    require(p["key_height_mm"]>=6 and p["key_width_mm"]>=6,"File guard locking key too small")
    heights=p["extension_heights_mm"];index=int(p["selected_extension_index"])
    require(0<=index<len(heights) and len(heights)>=2,"File guard needs at least two admitted length settings")
    top=heights[index];key_z=p["outer_height_mm"]-p["key_from_top_mm"]
    require(top-p["blade_length_mm"]>=p["outer_floor_mm"]+p["minimum_tip_gap_mm"],"Configured blade exceeds protected depth")
    require(p["handle_bearing_width_mm"]>d["iw"]+4.8 and p["handle_bearing_depth_mm"]>d["id"]+4.8,"File handle shoulder cannot bear on the protective mouth")
    for h in heights:
        bottom=h-p["extension_length_mm"]
        require(bottom>p["outer_floor_mm"]+3 and p["outer_height_mm"]-bottom>=p["minimum_overlap_mm"],"File guard length setting loses overlap or reaches the floor")
        local=h-(key_z+p["key_height_mm"])
        require(local>=p["collar_mm"]+8 and local+p["key_height_mm"]+p["key_vertical_clearance_mm"]<=p["extension_length_mm"]-8,"File guard lock window too close to an end")
    outer=prism(clipped(p["foot_width_mm"],p["foot_depth_mm"],6),p["foot_mm"]).translate((d["cx"],0,0))
    outer=outer.fuse(rect_loft(d["outer_width"]+12,d["outer_depth"]+12,p["foot_mm"]-.1,
                       d["outer_width"],d["outer_depth"],p["foot_mm"]+10,d["cx"]))
    outer=outer.fuse(block(d["outer_width"],d["outer_depth"],p["outer_height_mm"]-p["foot_mm"],d["cx"],0,p["foot_mm"]))
    outer=outer.cut(block(d["width"]+2*gap,d["depth"]+2*gap,p["outer_height_mm"]+2,d["cx"],0,p["outer_floor_mm"]))
    outer=outer.cut(block(p["key_width_mm"]+2*p["key_side_clearance_mm"],d["outer_depth"]+2,
                   p["key_height_mm"]+p["key_vertical_clearance_mm"],d["key_x"],0,key_z))
    extension=block(d["width"]+2*p["collar_overhang_mm"],d["depth"]+2*p["collar_overhang_mm"],p["collar_mm"],d["cx"])
    extension=extension.fuse(block(d["width"],d["depth"],p["extension_length_mm"]-p["collar_mm"]+.1,d["cx"],0,p["collar_mm"]-.1))
    extension=extension.cut(block(d["iw"],d["id"],p["extension_length_mm"]+2,0,0,-1))
    for h in heights:
        local=h-(key_z+p["key_height_mm"])
        extension=extension.cut(block(p["key_width_mm"]+2*p["key_side_clearance_mm"],d["depth"]+2,
                          p["key_height_mm"]+p["key_vertical_clearance_mm"],d["key_x"],0,local))
    key=guard_key(p)
    policy="Inspect the short horizontal key-window roofs. If the selected slicer generates local support, allow it inside the open tube and remove through both side ports before inserting the extension/key. Print the actual window coupon in the same orientation first."
    if coupon:
        # Crop production shells around their actual locking interfaces, adding
        # no substitute hole or reoriented roof. Both crops remain one solid.
        z0=key_z-10;outer=outer.intersect(block(d["outer_width"]+2,d["outer_depth"]+2,24,d["cx"],0,z0)).translate((0,0,-z0))
        local=top-(key_z+p["key_height_mm"]);start=local-10
        extension=extension.intersect(block(d["width"]+2,d["depth"]+2,24,d["cx"],0,start)).translate((0,0,-start))
        # Original print orientation is retained; fixture assembly inversion is explicit.
        poses_ext=[{"rotate_xyz_deg":[180,0,0],"translate_mm":[0,0,26]}]
        poses_key=[{"rotate_xyz_deg":[0,0,0],"translate_mm":[d["key_x"],0,10]}]
        prefix="coupon-";critical_outer=[0,10,10+p["key_height_mm"]+p["key_vertical_clearance_mm"],24];critical_ext=[0,10,10+p["key_height_mm"]+p["key_vertical_clearance_mm"],24]
    else:
        poses_ext=[{"rotate_xyz_deg":[180,0,0],"translate_mm":[0,0,top]}]
        poses_key=[{"rotate_xyz_deg":[0,0,0],"translate_mm":[d["key_x"],0,key_z]}]
        prefix="";critical_outer=[0,p["foot_mm"],p["outer_floor_mm"],key_z,key_z+p["key_height_mm"]+p["key_vertical_clearance_mm"],p["outer_height_mm"]]
        critical_ext=[0,p["collar_mm"],*[v for h in heights for v in (h-(key_z+p["key_height_mm"]),h-key_z+p["key_vertical_clearance_mm"])],p["extension_length_mm"]]
    return [part(prefix+"guard-body",outer,"Footed protective sheath body",critical_z_mm=critical_outer,coupon=coupon,
                 structural_targets_mm={"wall":wall,"floor":p["outer_floor_mm"]},
                 key_body_bearing_z_mm=10 if coupon else key_z,
                 support_policy=policy,handling="Hold the broad foot when retrieving a tool. The keyed sheath protects a measured blade envelope; it is not a transport latch or a universal file handle."),
        part(prefix+"guard-extension",extension,"Indexed telescoping guard extension",poses=poses_ext,critical_z_mm=critical_ext,coupon=coupon,
             protected_channel_mm=[d["iw"],d["id"]],
             retained_settings=[{"mouth_z_mm":h,"maximum_blade_length_mm":h-p["outer_floor_mm"]-p["minimum_tip_gap_mm"]} for h in heights] if not coupon else [],
             print_orientation="Print collar/cropped face down as exported; invert X180 for assembly.",support_policy=policy,
             handling="Remove the tool before changing length. Align the selected window, insert the offset key fully and verify its two outside bearing lands."),
        part(prefix+"guard-key",key,"Removable offset locking key",poses=poses_key,critical_z_mm=[0,p["key_height_mm"]],coupon=coupon,
             handling="The key remains outside the protected blade channel. It is manually removable and has no snap latch; check full engagement before use.")]

def coupons(p):
    rows=carousel(p["carousel"],section=True)
    q=p["suspension"];g=q["fit_clearance_mm"];floor=q["floor_mm"]
    receiver=block(q["root_width_mm"]+2*g+2*q["receiver_wall_mm"],q["upright_thickness_mm"]+2*g+2*q["receiver_wall_mm"],floor+q["root_depth_mm"])
    receiver=receiver.cut(block(q["root_width_mm"]+2*g,q["upright_thickness_mm"]+2*g,q["root_depth_mm"]+1,z=floor))
    root=prism(upright_profile(q,True),q["upright_thickness_mm"])
    rows.extend([part("coupon-root-receiver",receiver,"Suspension root receiver",poses=[{"rotate_xyz_deg":[0,0,0],"translate_mm":[100,0,0]}],critical_z_mm=[0,floor,floor+q["root_depth_mm"]],coupon=True),
        part("coupon-upright-root",root,"Actual flat-printed suspension root",poses=[{"rotate_xyz_deg":[90,0,0],"translate_mm":[100,q["upright_thickness_mm"]/2,floor]}],critical_z_mm=[0,q["upright_thickness_mm"]],coupon=True)])
    guard=file_guard(p["guard"],coupon=True)
    for row in guard:
        for pose in row["metadata"]["assembly_poses"]:pose["translate_mm"][1]+=80
    rows.extend(guard)
    return rows

def build(variant,p):
    return {VARIANTS[0]:spanner_gallery,VARIANTS[1]:t_dock,VARIANTS[2]:carousel,
            VARIANTS[3]:file_guard,VARIANTS[4]:coupons}[variant](p)

def validate_exports(variant,p,directory):
    path=Path(__file__).with_name("verification.py")
    spec=importlib.util.spec_from_file_location("tool_handling_verification",path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module.validate(variant,p,Path(directory))
