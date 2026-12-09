"""Parametric cold-work layout aids. Assumed envelopes require physical measurement.

Construction lives here; verification.py independently reads exported STL/STEP.
Every output is one bed-oriented solid. Historical collection files are untouched.
"""
from __future__ import annotations
import math
from pathlib import Path
import importlib.util
import cadquery as cq
from fablib import require

VARIANTS = (
    "centre-finding-square", "beam-compass-heads", "twin-v-saddles",
    "depth-collar-setting-station", "interface-and-contact-coupons",
)

PRODUCT_VARIANTS=VARIANTS[:4]

def box(x,y,z,ox=0,oy=0,oz=0):
    return cq.Solid.makeBox(x,y,z,cq.Vector(ox,oy,oz))

def centered(x,y,z,cx=0,cy=0,oz=0):
    return box(x,y,z,cx-x/2,cy-y/2,oz)

def prism(points,height,z=0):
    return cq.Workplane("XY").polyline(points).close().extrude(height).val().translate((0,0,z))

def union(*shapes):
    return shapes[0].fuse(*shapes[1:]).clean() if len(shapes)>1 else shapes[0]

def cyl(d,length,origin=(0,0,0),axis=(0,0,1)):
    return cq.Solid.makeCylinder(d/2,length,cq.Vector(*origin),cq.Vector(*axis))

def hexagon(af,length,origin=(0,0,0),axis="z"):
    r=af/math.sqrt(3)
    shape=prism([(r*math.cos(i*math.pi/3),r*math.sin(i*math.pi/3)) for i in range(6)],length)
    if axis=="x":shape=shape.rotate((0,0,0),(0,1,0),90)
    if axis=="y":shape=shape.rotate((0,0,0),(1,0,0),-90)
    return shape.translate(origin)

def pose(x=0,y=0,z=0,rx=0,ry=0,rz=0):
    return {"translate_mm":[x,y,z],"rotate_xyz_deg":[rx,ry,rz]}

def part(name,shape,role,poses=None,critical=None,**metadata):
    poses=poses or [pose()]
    return {"name":name,"shape":shape.clean(),"metadata":{
        "role":role,"quantity":len(poses),"assembly_poses":poses,
        "print_orientation":"As exported; the supplied flat face is on Z=0",
        "critical_z_mm":critical or [0,float(shape.BoundingBox().zmax)],
        "units":"mm","minimum_actual_face_feature_mm":1.3,
        "physical_status":"UNPRINTED / Experimental / Draft / HOLD",**metadata}}

def hardware_guard(p):
    require(3<=p["bolt_diameter"]<=6,"Fastener shank lies outside this qualified design range")
    require(.2<=p["bolt_clearance"]<=.6,"Bolt diametral clearance must be explicit and practical")
    require(p["nut_pocket_af"]-p["bolt_diameter"]-p["bolt_clearance"]>=2.7,
            "Hardware pocket leaves less than the intended 1.35 mm annular seat")
    require(p["nut_pocket_af"]>p["nut_af"] and p["nut_pocket_depth"]>p["nut_thickness"],
            "Measured nut does not fit the printed pocket")
    require(p["nut_backwall"]>=2.5,"Nut backing wall is too thin")

def rule_local(shape):
    """s along the 45-degree bisector; t perpendicular to its left."""
    return shape.rotate((0,0,0),(0,0,1),45)

def centre_square(p):
    hardware_guard(p)
    plate=p["plate_thickness"];w=p["rule_width"];t=p["rule_thickness"]
    margin=p["tongue_margin"];f=p["fence_thickness"];L=p["fence_length"]
    require(plate>=6,"Centre head plate is too thin")
    require(f>=6 and p["fence_height"]>=10,"Centre-head contact fences are too light")
    require(margin>=13 and p["clamp_bolt_offset"]>=6.5,"Rule-clamp side ligaments are too small")
    require(.15<=p["cap_to_head_gap"]<=.4,"Rule clamp requires a positive practical cap-to-head gap")
    require(t-p["cap_to_head_gap"]>=.4,"Measured rule is too thin for the retained side-datum rail")
    require(p["cap_thickness"]>=5,"Rule cap floor is too thin")
    require(p["outer_flange_width"]-f>=6,"Outboard head flange is too narrow")
    require(p["rule_length"]>=125 and 10<=w<=35,"Rule envelope outside the supported range")
    require(.15<=p["rule_side_allowance"]<=.5,"Rule side allowance outside practical range")
    require(plate>=p["nut_backwall"]+p["nut_pocket_depth"],"Head cannot contain its nut seats")
    for d in p["stock_diameters"]:
        require(12<=d<=2*(L-8),"Round stock reaches a fence end")
        require(p["rule_start_s"]+p["rule_length"]>d/math.sqrt(2)+d/2+4,"Rule does not cross the complete retained stock end")
    # All body material is outside the positive-X/positive-Y stock quadrant.
    # The measured rule lies against the flat underside at Z0; no thin rule
    # recess runs beneath a printed fence roof.
    outer=p["outer_flange_width"]
    plate_shape=union(box(outer,L+outer,plate,-outer,-outer),
                      box(L+outer,outer,plate,-outer,-outer),
                      rule_local(box(p["tongue_length"],w+2*margin,plate,p["tongue_start_s"],-margin,0)))
    fences=union(box(f,L+f,p["fence_height"],-f,-f,plate),box(L+f,f,p["fence_height"],-f,-f,plate))
    head=union(plate_shape,fences)
    cs=p["clamp_s"]-p["cap_length"]/2;rail=t-p["cap_to_head_gap"]
    cap=box(p["cap_length"],w+2*margin,p["cap_thickness"],cs,-margin)
    cap=union(cap,box(p["cap_length"],margin-p["rule_side_allowance"],rail,cs,-margin,p["cap_thickness"]),
              box(p["cap_length"],margin,rail,cs,w,p["cap_thickness"]))
    for bt in (-p["clamp_bolt_offset"],w+p["clamp_bolt_offset"]):
        hole=cyl(p["bolt_diameter"]+p["bolt_clearance"],plate+2,(p["clamp_s"],bt,-1))
        head=head.cut(rule_local(hole))
        head=head.cut(rule_local(hexagon(p["nut_pocket_af"],p["nut_pocket_depth"]+1,(p["clamp_s"],bt,p["nut_backwall"]))))
        cap=cap.cut(cyl(p["bolt_diameter"]+p["bolt_clearance"],p["cap_thickness"]+rail+2,(p["clamp_s"],bt,-1)))
    cap=rule_local(cap);cz=-p["cap_thickness"]-t
    return [part("centre-head",head,"Outboard 90-degree contact head with flat underside rule datum",critical=[0,p["nut_backwall"],plate,plate+p["fence_height"]],
                 handling="Clamp the measured rule against the underside and cap side datum, then reverse the whole assembly onto the round-stock end. Both fence planes and the rule working face reference end plane Z0.",
                 working_end_plane_in_display_coordinates_mm=0),
            part("rule-clamp",cap,"Underside compression cap with open side-datum rails",[pose(z=cz)],
                 [0,p["cap_thickness"],p["cap_thickness"]+rail],
                 cap_to_head_gap_mm=p["cap_to_head_gap"],hardware_assumption="Two measured screws from beneath cap into top-loaded head nuts. The rule is the positive clamp bearing, not adjacent printed lands.")]

def faceted_box(width,depth,height,cx=0,cy=0,z=0,cut=2):
    x=width/2;y=depth/2;c=cut
    return prism([(cx-x+c,cy-y),(cx+x-c,cy-y),(cx+x,cy-y+c),(cx+x,cy+y-c),
                  (cx+x-c,cy+y),(cx-x+c,cy+y),(cx-x,cy+y-c),(cx-x,cy-y+c)],height,z)

def xz_prism(points,depth,y0):
    # Workplane XZ extrudes toward -Y; translate to the requested positive span.
    return cq.Workplane("XZ").polyline(points).close().extrude(depth).val().translate((0,y0+depth,0))

def yz_prism(points,length,x0):
    return cq.Workplane("YZ").polyline(points).close().extrude(length).val().translate((x0,0,0))

def beam_head(p,tool_diameter):
    floor=p["beam_floor"];top=floor+p["beam_height"]-p["clamp_gap"]
    head=faceted_box(p["head_length"],p["head_width"],top,cut=3)
    head=head.cut(centered(p["head_length"]+2,p["beam_width"]+2*p["beam_side_clearance"],top+1,oz=floor))
    pod=faceted_box(p["pod_width"],p["pod_width"],top,cy=p["tool_axis_y"],cut=2)
    head=union(head,pod)
    head=head.cut(cyl(tool_diameter+2*p["tool_radial_clearance"],top+2,(0,p["tool_axis_y"],-1)))
    for y in (-p["beam_bolt_y"],p["beam_bolt_y"]):
        head=head.cut(cyl(p["bolt_diameter"]+p["bolt_clearance"],top+2,(0,y,-1)))
    back=p["pod_width"]/2-p["nut_backwall"]-p["nut_pocket_depth"]
    head=head.cut(cyl(p["bolt_diameter"]+p["bolt_clearance"],p["pod_width"],(0,p["tool_axis_y"],p["side_screw_z"]),(1,0,0)))
    head=head.cut(box(p["nut_pocket_depth"],p["nut_pocket_af"],top+1,
                      back,p["tool_axis_y"]-p["nut_pocket_af"]/2,p["side_screw_z"]-p["nut_pocket_af"]/math.sqrt(3)))
    return head

def beam_compass(p):
    hardware_guard(p)
    require(p["beam_floor"]>=5,"Beam head floor is too thin")
    require(.5<=p["clamp_gap"]<=1.2,"Beam clamp requires a positive open compression gap")
    require(.15<=p["beam_side_clearance"]<=.5,"Beam side clearance outside practical range")
    require(p["pod_width"]/2-p["nut_backwall"]-p["nut_pocket_depth"]-(p["pencil_diameter"]/2+p["tool_radial_clearance"])>=2.5,
            "Side screw nut backing against the pencil bore is too thin")
    require(p["beam_bolt_y"]-p["nut_pocket_af"]/math.sqrt(3)-p["beam_width"]/2-p["beam_side_clearance"]>=2.5,
            "Beam channel and nut pockets leave insufficient structural material")
    require(p["head_width"]/2-p["beam_bolt_y"]-p["nut_pocket_af"]/math.sqrt(3)>=2,
            "Beam fastener outer rim is too thin")
    require(p["radius"]>=p["head_length"]+8,"Compass heads collide at the requested radius")
    require(p["beam_start_x"]<=-p["head_length"]/2-20 and
            p["beam_start_x"]+p["beam_length"]>=p["radius"]+p["head_length"]/2+20,
            "Beam does not provide safe head end margins")
    top=p["beam_floor"]+p["beam_height"]-p["clamp_gap"]
    require(p["side_screw_z"]-p["nut_pocket_af"]/math.sqrt(3)>=2.5 and
            top-p["side_screw_z"]-p["nut_pocket_af"]/math.sqrt(3)>=2.5,"Side clamp roof or floor is too thin")
    require(p["tool_axis_y"]+p["pod_width"]/2>=-p["head_width"]/2+2.5,"Tool pod lacks structural overlap with beam head")
    require(p["side_bolt_length"]>=p["nut_pocket_depth"]+3,"Side screw lacks engagement reach")
    cap=faceted_box(p["head_length"],p["head_width"],p["cap_thickness"],cut=3)
    for y in (-p["beam_bolt_y"],p["beam_bolt_y"]):
        cap=cap.cut(cyl(p["bolt_diameter"]+p["bolt_clearance"],p["cap_thickness"]+2,(0,y,-1)))
        cap=cap.cut(hexagon(p["nut_pocket_af"],p["nut_pocket_depth"]+1,(0,y,p["nut_backwall"])))
    support={"policy":"Evaluate with supports; horizontal side-clamp hardware passages may need local support",
             "removal_access":"The nut loads from the open top and the screw enters from the outside; the vertical tool bore stays open. Print side-clamp-pod coupon first; clear support without enlarging its backing wall.",
             "coupon":"interface-and-contact-coupons/side-clamp-pod.stl"}
    return [part("pivot-head",beam_head(p,p["pivot_diameter"]),"Measured pivot shaft and beam clamp",
                 critical=[0,p["side_screw_z"]-p["nut_pocket_af"]/math.sqrt(3),p["beam_floor"],p["side_screw_z"]-(p["bolt_diameter"]+p["bolt_clearance"])/2,p["side_screw_z"]+(p["bolt_diameter"]+p["bolt_clearance"])/2,top],support_policy=support),
            part("pencil-head",beam_head(p,p["pencil_diameter"]),"Measured pencil shaft and independently positioned beam clamp",
                 [pose(x=p["radius"])],[0,p["side_screw_z"]-p["nut_pocket_af"]/math.sqrt(3),p["beam_floor"],p["side_screw_z"]-(p["bolt_diameter"]+p["bolt_clearance"])/2,p["side_screw_z"]+(p["bolt_diameter"]+p["bolt_clearance"])/2,top],support_policy=support),
            part("beam-cap",cap,"Floating compression cap; supplied beam is essential to bearing",
                 [pose(z=p["beam_floor"]+p["beam_height"]),pose(x=p["radius"],z=p["beam_floor"]+p["beam_height"])],
                 [0,p["nut_backwall"],p["cap_thickness"]],compression_gap_mm=p["clamp_gap"])]

def saddle_shape(p):
    a=p["saddle_foot_width"]/2;b=p["saddle_body_width"]/2
    h=p["saddle_height"];f=p["saddle_foot_height"];r=p["saddle_shoulder_z"]
    saddle=xz_prism([(-a,0),(a,0),(a,f),(b,r),(b,h),(-b,h),(-b,r),(-a,f)],p["saddle_depth"],-p["saddle_depth"]/2)
    root=p["v_root_z"];flat=p["v_root_width"]/2;reach=b+20
    cut=xz_prism([(-reach,h+30),(reach,h+30),(reach,root+reach-flat),(flat,root),(-flat,root),(-reach,root+reach-flat)],
                 p["saddle_depth"]+2,-p["saddle_depth"]/2-1)
    return saddle.cut(cut)

def twin_saddles(p):
    require(p["base_floor"]>=6 and p["socket_wall"]>=6,"Saddle base or socket walls are too thin")
    require(p["saddle_shoulder_z"]-p["saddle_foot_height"]>=
            (p["saddle_body_width"]-p["saddle_foot_width"])/2,"Saddle expands faster than a 45 degree printable wall")
    require(p["saddle_height"]-p["v_root_z"]>=15,"V saddle has insufficient support height")
    require(.2<=p["socket_clearance"]<=.5,"Saddle socket clearance outside practical range")
    require(p["v_root_width"]>=2.6,"V root flat falls below its family target")
    require(len(p["active_stations"])==2 and len(set(p["active_stations"]))==2,"Two distinct saddle stations are required")
    for i in p["active_stations"]:require(0<=i<len(p["stations_y"]),"Saddle station index invalid")
    a=p["v_root_z"]-p["v_root_width"]/2
    for d in p["stock_diameters"]:
        r=d/2;bottom=a+r*math.sqrt(2)-r
        require(bottom-p["v_root_z"]>=1,"Stock bottoms against the V root rather than both faces")
        require(a+r/math.sqrt(2)<=p["saddle_height"]-4,"Stock tangency too close to saddle lip")
    spacing=abs(p["stations_y"][p["active_stations"][0]]-p["stations_y"][p["active_stations"][1]])
    require(spacing>=p["saddle_depth"]+15,"Saddle stations are too close")
    require(p["stock_length"]>=spacing+p["saddle_depth"]+20,"Stock does not reach both saddles with end margins")
    base=faceted_box(p["base_width"],p["base_length"],p["base_floor"],cut=7)
    sx=p["saddle_foot_width"]+2*p["socket_clearance"];sy=p["saddle_depth"]+2*p["socket_clearance"]
    for y in p["stations_y"]:
        require(abs(y)+(sy+2*p["socket_wall"])/2<=p["base_length"]/2-3,"Saddle pod reaches base edge")
        pod=faceted_box(sx+2*p["socket_wall"],sy+2*p["socket_wall"],p["saddle_foot_height"],cy=y,z=p["base_floor"],cut=3)
        pod=pod.cut(centered(sx,sy,p["saddle_foot_height"]+1,cy=y,oz=p["base_floor"]))
        base=union(base,pod)
    saddle=saddle_shape(p)
    poses=[pose(y=p["stations_y"][i],z=p["base_floor"]) for i in p["active_stations"]]
    return [part("spacing-base",base,"Three keyed rectangular sockets with two selectable support positions",
                 critical=[0,p["base_floor"],p["base_floor"]+p["saddle_foot_height"]]),
            part("v-saddle",saddle,"Passive 90 degree V contact saddle; two copies",poses,
                 [0,p["saddle_foot_height"],p["saddle_shoulder_z"],p["v_root_z"],p["saddle_height"]],
                 contact_model="Two line tangencies per cylindrical workpiece section; no finite contact-area claim")]

def station(p):
    hardware_guard(p)
    r=p["tool_diameter"]/2;z=p["axis_height"];a=z-2*r
    require(5<=p["tool_diameter"]<=12,"Tool diameter outside qualified station range")
    require(p["v_root_width"]>=2.6,"Station V-root flat is too narrow")
    require(r-p["v_root_width"]/2*math.sqrt(3)>=.2,"Tool bottoms on the station V-root flat")
    require(p["base_floor"]>=6 and p["nut_channel_floor"]>=2.5,"Station base or nut ledges are too thin")
    require((p["nut_channel_width"]-p["bolt_diameter"]-p["bolt_clearance"])/2>=1.4,"Nut channel leaves less than 1.4 mm ledges")
    require(p["nut_channel_width"]>p["nut_af"],"Sliding nut does not fit its channel")
    require(p["depth_min"]<=p["depth"]<=p["depth_max"],"Requested collar setting exceeds retained travel")
    require(p["depth_min"]>=18 and p["depth_max"]<=55,"Station travel would collide with datum or fixed rests")
    require(p["gusset_overlap"]>=2,"Fork gussets need a positive 2 mm junction")
    require(p["collar_diameter"]>p["fork_opening"]+6,"Collar face has insufficient stop overlap")
    require(p["fork_opening"]>=p["tool_diameter"]+1.5,"Collar fork has inadequate shaft clearance")
    require(p["tool_length"]>max(p["support_x"])+p["support_thickness"]/2+8,"Tool does not reach rear support")
    require(p["plain_shank_start"]<=min(p["support_x"])-p["support_thickness"]/2 and
            p["plain_shank_end"]>=max(p["support_x"])+p["support_thickness"]/2,"Support would bear on an unspecified flute or delicate region")
    base=faceted_box(p["base_length"],p["base_width"],p["base_floor"],cx=p["base_start_x"]+p["base_length"]/2,cut=6)
    # Underside-loadable nut trough: its upper ledges resist upward screw pull.
    base=base.cut(box(p["channel_end"]-p["channel_start"],p["nut_channel_width"],p["base_floor"]-p["nut_channel_floor"]+1,
                      p["channel_start"],p["clamp_axis_y"]-p["nut_channel_width"]/2,-1))
    base=base.cut(box(p["channel_end"]-p["channel_start"]-4,p["bolt_diameter"]+p["bolt_clearance"],p["base_floor"]+2,
                      p["channel_start"]+2,p["clamp_axis_y"]-(p["bolt_diameter"]+p["bolt_clearance"])/2,-1))
    base=base.cut(box(p["datum_foot_x"]+2*p["datum_clearance"],p["datum_width"]+2*p["datum_clearance"],p["base_floor"]+1,
                      -p["datum_foot_x"]-p["datum_clearance"],-p["datum_width"]/2-p["datum_clearance"],p["datum_floor"]))
    for sign in (-1,1):
        yy=sign*(p["sled_width"]/2+p["slide_clearance"])
        if sign<0:yy-=p["guide_wall"]
        base=union(base,box(p["guide_end"]-p["guide_start"],p["guide_wall"],p["guide_height"],p["guide_start"],yy,p["base_floor"]))
    root=a+p["v_root_width"]/2*math.sqrt(3);span=p["support_width"]/2+8
    for x in p["support_x"]:
        rest=box(p["support_thickness"],p["support_width"],p["support_top"]-p["base_floor"],x-p["support_thickness"]/2,-p["support_width"]/2,p["base_floor"])
        cut=yz_prism([(-span,p["support_top"]+30),(span,p["support_top"]+30),(span,a+span*math.sqrt(3)),
                      (p["v_root_width"]/2,root),(-p["v_root_width"]/2,root),(-span,a+span*math.sqrt(3))],
                      p["support_thickness"]+2,x-p["support_thickness"]/2-1)
        base=union(base,rest.cut(cut))
    foot=faceted_box(p["sled_length"],p["sled_width"],p["sled_height"],cx=p["sled_start_x"]+p["sled_length"]/2,cut=2)
    local_axis=z-p["base_floor"];fork_top=local_axis+p["collar_diameter"]/2+3
    fork=box(p["fork_thickness"],p["fork_width"],fork_top-p["sled_height"],-p["fork_thickness"],-p["fork_width"]/2,p["sled_height"])
    half=p["fork_opening"]/2;root_z=local_axis-half;c=p["fork_root_chamfer"]
    require(half-c>=1.5,"Collar fork root flat is too narrow")
    relief=yz_prism([(-half,fork_top+1),(half,fork_top+1),(half,root_z+c),(half-c,root_z),
                     (-half+c,root_z),(-half,root_z+c)],p["fork_thickness"]+2,-p["fork_thickness"]-1)
    fork=fork.cut(relief)
    sled=union(foot,fork)
    for sign in (-1,1):
        yy=p["fork_width"]/2-p["gusset_overlap"] if sign>0 else -p["fork_width"]/2-p["gusset_width"]
        gus=xz_prism([(0,p["sled_height"]),(p["gusset_run"],p["sled_height"]),(0,fork_top)],p["gusset_width"]+p["gusset_overlap"],yy)
        sled=union(sled,gus)
    sled=sled.cut(cyl(p["bolt_diameter"]+p["bolt_clearance"],p["sled_height"]+2,(p["sled_bolt_x"],p["clamp_axis_y"],-1)))
    dh=p["datum_height"]-p["datum_floor"];fh=p["base_floor"]-p["datum_floor"]
    datum=xz_prism([(-p["datum_foot_x"],0),(0,0),(0,dh),(-p["datum_wall"],dh),
                    (-p["datum_wall"],20),(-p["datum_foot_x"],fh)],p["datum_width"],-p["datum_width"]/2)
    return [part("station-base",base,"Underside nut-channel slide and two plain-shank V rests",
                 critical=[0,p["datum_floor"],p["base_floor"]-p["nut_channel_floor"],p["base_floor"],p["base_floor"]+p["guide_height"],root,p["support_top"]],
                 support_policy="Evaluate the underside nut-channel roof and 1.45 mm upper ledges in this orientation. Any support is removable from the open underside before nut installation. Print station-channel-section coupon first."),
            part("collar-stop",sled,"Accessible collar fork and opposed lateral measuring ears",[pose(x=p["depth"],z=p["base_floor"])],
                 [0,p["sled_height"],local_axis-p["fork_opening"]/2,local_axis,fork_top]),
            part("tip-datum",datum,"Replaceable flat tip datum with measuring wings",[pose(z=p["datum_floor"])],
                 [0,fh,20,dh])]

def coupons(p):
    r=p["rule"];v=p["saddles"];b=p["beam"];t=p["station"]
    require(len(p["rule_allowances"])==3 and all(.15<=c<=.5 for c in p["rule_allowances"]),"Rule coupon needs three practical side allowances")
    require(len(p["foot_clearances"])==3 and all(.15<=c<=.5 for c in p["foot_clearances"]),"Foot coupon needs three practical side clearances")
    rail=r["rule_thickness"]-r["cap_to_head_gap"];plate=r["cap_thickness"]+rail;rule=box(40,90,plate,-20,-45)
    for y,c in zip((-28,0,28),p["rule_allowances"]):
        rule=rule.cut(box(42,r["rule_width"]+c,rail,-21,y-r["rule_width"]/2-c,r["cap_thickness"]))
    fit=box(152,40,v["base_floor"]+v["saddle_foot_height"],-76,-20)
    for x,c in zip((-48,0,48),p["foot_clearances"]):
        fit=fit.cut(centered(v["saddle_foot_width"]+2*c,v["saddle_depth"]+2*c,v["saddle_foot_height"]+1,cx=x,oz=v["base_floor"]))
    foot=centered(v["saddle_foot_width"],v["saddle_depth"],v["saddle_foot_height"])
    pod=beam_head(b,b["pencil_diameter"]).intersect(centered(b["pod_width"],b["pod_width"],30,cy=b["tool_axis_y"])).translate((0,-b["tool_axis_y"],0))
    station_parts=station(t)
    channel=station_parts[0]["shape"].intersect(box(80,t["base_width"],t["base_floor"]+t["guide_height"],18,-t["base_width"]/2,0)).translate((-58,0,0))
    bridge=station_parts[1]["shape"].intersect(box(100,100,t["sled_height"],-40,-50,0))
    return [part("rule-fit-strip",rule,"Three actual-depth channels for a measured rule; listed side allowance is total channel addition",critical=[0,r["cap_thickness"],plate]),
            part("saddle-fit-strip",fit,"Three representative rectangular foot sockets with different radial clearances",[pose(y=130)],[0,v["base_floor"],v["base_floor"]+v["saddle_foot_height"]]),
            part("saddle-foot-gauge",foot,"Actual saddle foot cross-section",[pose(y=130,z=v["base_floor"])],[0,v["saddle_foot_height"]]),
            part("side-clamp-pod",pod,"Exact crop of pencil head; top-loaded nut, bore and outward backing wall",[pose(x=70)],
                 [0,b["side_screw_z"]-b["nut_pocket_af"]/math.sqrt(3),b["side_screw_z"]-(b["bolt_diameter"]+b["bolt_clearance"])/2,b["side_screw_z"],b["side_screw_z"]+(b["bolt_diameter"]+b["bolt_clearance"])/2,b["beam_floor"]+b["beam_height"]-b["clamp_gap"]],
                 support_policy="Inspect side screw bore roof. If the slicer or printer needs local support, remove it through the outside screw mouth and open top nut slot before hardware fitting."),
            part("station-channel-section",channel,"Actual base crop containing underside nut roof, closed slot end and full guide profiles",[pose(y=230)],
                 [0,t["base_floor"]-t["nut_channel_floor"],t["base_floor"],t["base_floor"]+t["guide_height"]],
                 support_policy="Evaluate underside channel ledges and the closed-end roof as exported. Support is removable from the open underside before nut installation; validate this coupon first."),
            part("station-clamp-bridge",bridge,"Exact carriage-foot crop with actual clamp-bolt position",[pose(y=230,z=t["base_floor"])],[0,t["sled_height"]])]

def build(variant,p):
    require(variant in VARIANTS,"Unknown layout-assist variant")
    if variant=="centre-finding-square":return centre_square(p)
    if variant=="beam-compass-heads":return beam_compass(p)
    if variant=="twin-v-saddles":return twin_saddles(p)
    if variant=="depth-collar-setting-station":return station(p)
    if variant=="interface-and-contact-coupons":return coupons(p)
    raise ValueError("Variant implementation is still in progress")

def validate_exports(variant,p,directory):
    path=Path(__file__).with_name("verification.py")
    spec=importlib.util.spec_from_file_location("layout_assist_verification",path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module.validate(variant,p,Path(directory))
