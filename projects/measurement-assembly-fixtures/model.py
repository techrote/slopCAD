"""Measurement and Assembly Fixtures — CadQuery source, millimetres.

All exported pieces are individually printable at Z=0. Assembly poses apply
X/Y/Z rotations about the exported origin, then translation. Instrument and
hardware envelopes are explicit measurements to replace, not brand models.
"""
from __future__ import annotations
import math
import cadquery as cq

VARIANTS = ["square-fork-nest", "micrometer-frame-cradle", "pcb-slide-cradle",
            "corner-clamp-fixture", "fit-and-window-coupons"]
PRODUCT_VARIANTS = VARIANTS[:4]
SIDE_CLAMP_SUPPORT_POLICY = (
    "Local removable support recommended at the horizontal side nut/screw roofs. "
    "Allow support from the model as well as the bed; build-plate-only support "
    "can miss the internal rail-channel starts. Print crown-down as exported. "
    "Remove all support before inserting nuts or fitting rails, then check full "
    "nut backing contact, bolt passage and free sliding. Test the actual-interface coupon first.")


def need(condition, message):
    if not condition:
        raise ValueError(message)


def polygon(length, width, corner=0):
    need(length > 0 and width > 0, "Positive footprint required")
    x, y = length / 2, width / 2
    c = min(corner, length / 3, width / 3)
    if c == 0:
        return [(-x, -y), (x, -y), (x, y), (-x, y)]
    return [(-x+c,-y),(x-c,-y),(x,-y+c),(x,y-c),(x-c,y),(-x+c,y),(-x,y-c),(-x,-y+c)]


def block(length, width, height, x=0, y=0, z=0, corner=0):
    need(height > 0, "Positive block height required")
    return (cq.Workplane("XY").polyline(polygon(length, width, corner)).close()
            .extrude(height).val().translate((x, y, z)))


def join(*shapes):
    return shapes[0].fuse(*shapes[1:]).clean()


def pose(x=0, y=0, z=0, rx=0, ry=0, rz=0):
    return {"translate_mm": [x,y,z], "rotate_xyz_deg": [rx,ry,rz]}


def upside_down(shape):
    height = shape.BoundingBox().zmax
    need(abs(shape.BoundingBox().zmin) < 1e-6, "Flip requires a zero-based piece")
    return shape.rotate((0,0,0),(1,0,0),180).translate((0,0,height)).clean(), height


def part(name, shape, role, poses=None, critical=(), **extra):
    need(shape.isValid(), f"Invalid solid: {name}")
    need(len(shape.Solids()) == 1 and shape.Volume() > 0, f"One positive solid required: {name}")
    need(abs(shape.BoundingBox().zmin) < 1e-6, f"Print piece not on Z=0: {name}")
    poses = poses or [pose()]
    return {"name": name, "shape": shape, "features": [], "metadata": {
        "role": role, "units": "mm", "quantity": len(poses), "assembly_poses": poses,
        "critical_z_mm": sorted(set(float(z) for z in critical)),
        "print_orientation": "Use the exported orientation, flat first face at Z=0",
        "disposition": "Experimental / Draft / HOLD; physical printing and fitting untested",
        "minimum_actual_face_feature_mm": 1.3, **extra}}


def rest_geometry(p, rise=None):
    rise = p["rest_rise"] if rise is None else rise
    foot = block(p["foot_x"], p["foot_y"], p["seat_depth"], corner=.8)
    ramp = max((p["rest_x"]-p["foot_x"])/2, (p["rest_y"]-p["foot_y"])/2)
    need(ramp > 0 and rise >= ramp, "Rest rise is too short for the underside ramp")
    loft = (cq.Workplane("XY", origin=(0,0,p["seat_depth"]))
            .polyline(polygon(p["foot_x"],p["foot_y"],.8)).close()
            .workplane(offset=ramp).polyline(polygon(p["rest_x"],p["rest_y"],1.4)).close()
            .loft(ruled=True).val())
    pieces = [foot, loft]
    if rise > ramp + 1e-6:
        pieces.append(block(p["rest_x"],p["rest_y"],rise-ramp,
                            z=p["seat_depth"]+ramp,corner=1.4))
    return join(*pieces)


def rest_layers(p,rise=None):
    rise=p["rest_rise"] if rise is None else rise
    ramp=max((p["rest_x"]-p["foot_x"])/2,(p["rest_y"]-p["foot_y"])/2)
    return [p["seat_depth"],p["seat_depth"]+ramp,p["seat_depth"]+rise]


def seat(x,y,p,clearance=None):
    c = p["seat_clearance"] if clearance is None else clearance
    return block(p["foot_x"]+2*c,p["foot_y"]+2*c,p["seat_depth"]+1,
                 x,y,p["floor"]-p["seat_depth"],.8)


def rest_guard(p):
    need(p["floor"] >= 5, "Open-frame floor must be at least 5 mm")
    need(p["floor"]-p["seat_depth"] >= 2.4, "Locating socket leaves less than 2.4 mm floor")
    need(p["seat_depth"] >= 2.4, "Locating depth is too shallow")
    need(.15 <= p["seat_clearance"] <= .6, "Seat clearance outside the qualified coupon range")
    need(min(p["foot_x"],p["foot_y"]) >= 7, "Locating foot is too narrow")
    need(p["wall"] >= 4 and p["top_bevel"] <= p["wall"]-2.4, "Protective rim is too thin")
    need("seat_z_clearance" not in p, "Feet must rest on socket floors; no floating clearance control")


def side_scoop_x(y, x, width, low, top, depth):
    shoulder = min(width*.2, (top-low)*.6)
    pts=[(-width/2+shoulder,low),(width/2-shoulder,low),(width/2,top+1),(-width/2,top+1)]
    return cq.Workplane("YZ").polyline(pts).close().extrude(depth,both=True).val().translate((x,y,0))


def side_scoop_y(x, y, width, low, top, depth):
    shoulder = min(width*.2, (top-low)*.6)
    pts=[(-width/2+shoulder,low),(width/2-shoulder,low),(width/2,top+1),(-width/2,top+1)]
    return cq.Workplane("XZ").polyline(pts).close().extrude(depth,both=True).val().translate((x,y,0))


def square_layout(p):
    sw,sl,bl,bw,c,w=p["stock_width"],p["stock_length"],p["blade_length"],p["blade_width"],p["instrument_clearance"],p["wall"]
    by=sl/2-bw/2
    end=sw/2+bl
    sy=sl*p["stock_support_fraction"]
    bx=sw/2+bl*p["blade_support_fraction"]
    return {"blade_y":by,"blade_end":end,"stock_half_x":sw/2+c+w,
            "stock_half_y":sl/2+c+w,"blade_half_y":bw/2+c+w,
            "stock_seats":[[0,-sy],[0,sy]],"blade_seat":[bx,by]}


def square_nest(p):
    rest_guard(p);d=square_layout(p)
    need(p["blade_face_offset"] >= 0, "Blade contact offset cannot be negative")
    need(p["blade_length"] >= 110 and p["stock_length"] >= 80, "Square arms are too short for this support layout")
    need(.25 <= p["stock_support_fraction"] <= .38 and .45 <= p["blade_support_fraction"] <= .65,
         "Square support fractions leave inadequate end support")
    need(p["rest_x"] <= p["stock_width"]-4 and p["rest_y"] <= p["blade_width"]-4,
         "Rests approach the square's measuring edges")
    contact=p["floor"]+p["rest_rise"]
    need(p["height"] >= contact+max(p["stock_thickness"],p["blade_face_offset"]+p["blade_thickness"])+1.5,
         "Square rises above the protective guard allowance")
    c,w=p["instrument_clearance"],p["wall"]
    start=-p["stock_width"]/2
    end=d["blade_end"]+c+w
    need(end+d["stock_half_x"] <= 240, "Square nest exceeds the supported print footprint")
    body=join(block(2*d["stock_half_x"],2*d["stock_half_y"],p["height"],corner=3),
              block(end-start,2*d["blade_half_y"],p["height"],(start+end)/2,d["blade_y"],corner=3))
    body=cq.Workplane(obj=body).edges(">Z").chamfer(p["top_bevel"]).val()
    stock_bay=block(p["stock_width"]+2*c,p["stock_length"]+2*c,p["height"],z=p["floor"],corner=1.5)
    blade_start=-p["stock_width"]/2
    blade_end=d["blade_end"]+c
    blade_bay=block(blade_end-blade_start,p["blade_width"]+2*c,p["height"],
                    (blade_end+blade_start)/2,d["blade_y"],p["floor"],1.5)
    body=body.cut(stock_bay.fuse(blade_bay))
    # Open windows remove the broad tray floor between independent contact pods.
    body=body.cut(block(p["stock_width"]*.45,p["stock_length"]*.22,p["floor"]+2,z=-1,corner=2))
    for f in (.24,.79):
        x=p["stock_width"]/2+p["blade_length"]*f
        body=body.cut(block(p["blade_length"]*.12,p["blade_width"]*.42,p["floor"]+2,x,d["blade_y"],-1,2))
    for x,y in [*d["stock_seats"],d["blade_seat"]]:body=body.cut(seat(x,y,p))
    body=body.cut(side_scoop_x(0,-d["stock_half_x"],36,contact-2,p["height"],w+c+2))
    body=body.cut(side_scoop_y(d["blade_seat"][0],d["blade_y"]-d["blade_half_y"],36,
                              contact+p["blade_face_offset"]-1.5,p["height"],w+c+2)).clean()
    az=p["floor"]-p["seat_depth"]
    return [part("square-nest",body,"Open L-shaped horizontal nest with independent stock/blade support heights",
                 critical=[az,p["floor"],contact-2,contact+p["blade_face_offset"]-1.5,p["height"]-p["top_bevel"]],
                 contact_layout=d,instrument_envelope_is_assumed=True),
            part("stock-rest",rest_geometry(p),"Stock-face rest; two required",[pose(x,y,az) for x,y in d["stock_seats"]],
                 rest_layers(p)),
            part("blade-rest",rest_geometry(p,p["rest_rise"]+p["blade_face_offset"]),
                 "Raised blade-face rest, clear of both measuring edges",[pose(*d["blade_seat"],az)],
                 rest_layers(p,p["rest_rise"]+p["blade_face_offset"]))]


def micrometer_layout(p):
    half=p["frame_contact_span"]/2
    strip=p["frame_band_width"]/2+p["instrument_clearance"]+p["wall"]
    return {"half_span":half,"strip_half":strip,
            "contacts":[[0,-p["frame_back_y"]],[-half,p["arm_contact_y"]],[half,p["arm_contact_y"]]],
            "front":p["sensitive_half_width"]+p["instrument_clearance"]+p["wall"]+1,
            "end":p["thimble_end_x"]+p["instrument_clearance"]+p["wall"]}


def micrometer_cradle(p):
    rest_guard(p);d=micrometer_layout(p);a,s,b=d["half_span"],d["strip_half"],p["frame_back_y"]
    need(p["frame_band_width"] >= max(p["rest_x"],p["rest_y"])+2,
         "Micrometer rest reaches outside the measured frame contact band")
    need(p["rest_rise"]-p["sensitive_drop"] >= 2, "Micrometer spindle/anvil underside lacks clearance")
    need(-b+p["rest_y"] < p["arm_contact_y"] < -p["rest_y"]/2-2, "Arm contacts are not separated from back or axis")
    need(p["arm_contact_y"]+p["rest_y"]/2<=-p["sensitive_half_width"]-2,
         "Frame rest approaches the sensitive sleeve envelope")
    need(p["height"] >= p["floor"]+p["rest_rise"]+p["frame_thickness"]+1.5,
         "Micrometer frame exceeds guards")
    need(d["end"]+a+s <= 230, "Micrometer cradle exceeds the supported footprint")
    z=p["floor"]
    body=join(block(2*(a+s),2*s,z,y=-b),
              block(2*s,b+s+d["front"],z,-a,(d["front"]-b-s)/2),
              block(2*s,b+s+d["front"],z,a,(d["front"]-b-s)/2),
              block(d["end"]-a,2*s,z,(d["end"]+a)/2,p["arm_contact_y"]))
    gh=p["height"]-z;w=p["wall"]
    # Flush square guard toes cover the matching base. Faceting these corners
    # left isolated 1 mm triangular ledges on the exposed floor (run 48192411552).
    guards=[block(2*(a+s),w,gh+.05,0,-b-s+w/2,z-.05),
            block(w,b+s+d["front"],gh+.05,-a-s+w/2,(d["front"]-b-s)/2,z-.05),
            block(w,b+s+d["front"],gh+.05,a+s-w/2,(d["front"]-b-s)/2,z-.05),
            block(2*s,w,gh+.05,-a,d["front"]-w/2,z-.05),
            block(2*s,w,gh+.05,a,d["front"]-w/2,z-.05),
            block(w,2*s,gh+.05,d["end"]-w/2,p["arm_contact_y"],z-.05)]
    body=join(body,*guards)
    # Clear the sleeve route through the right guard while keeping a lower sill.
    body=body.cut(block(w+2,2*p["sensitive_half_width"]+2*p["instrument_clearance"],p["height"],
                         a+s-w/2,0,z+p["rest_rise"]-p["sensitive_drop"]-1))
    for x,y in d["contacts"]:body=body.cut(seat(x,y,p))
    body=body.clean();az=z-p["seat_depth"]
    return [part("frame-cradle",body,"Three frame-only contact islands, open metrology centre and thimble guard",
                 critical=[az,z,z+p["rest_rise"]-p["sensitive_drop"]-1,p["height"]],
                 contact_layout=d,instrument_envelope_is_assumed=True),
            part("frame-rest",rest_geometry(p),"Three removable flat frame rests; no spindle or anvil loading",
                 [pose(x,y,az) for x,y in d["contacts"]],rest_layers(p))]


def hex_prism(af,height,x=0,y=0,z=0,axis="z",sign=1):
    radius=af/math.sqrt(3)
    points=[(radius*math.cos(i*math.pi/3),radius*math.sin(i*math.pi/3)) for i in range(6)]
    s=cq.Workplane("XY").polyline(points).close().extrude(height).val()
    if axis=="y":s=s.rotate((0,0,0),(1,0,0),-90*sign)
    return s.translate((x,y,z))


def cylinder(radius,height,origin,axis=(0,0,1)):
    return cq.Solid.makeCylinder(radius,height,cq.Vector(*origin),cq.Vector(*axis))


def pcb_layout(p):
    rail_y=p["board_width"]/2+p["rail_board_margin"]
    half=p["rail_width"]/2+p["slide_clearance"]
    outer=rail_y+half+p["guide_wall"]
    plate_top=p["guide_depth"]+p["carriage_plate"]
    bottom=p["rail_height"]-p["guide_depth"]
    travel=p["rail_length"]/2-p["end_bar_width"]-p["carriage_length"]/2-p["end_stop_clearance"]
    return {"rail_y":rail_y,"slot_half":half,"outer_y":outer,"carriage_local_top":plate_top,
            "carriage_bottom_z":bottom,"carriage_top_z":p["rail_height"]+p["carriage_plate"],
            "travel_half":travel,"post_y":p["board_width"]/2-p["post_width"]/2-p["board_side_margin"],
            "end_centres":[-p["board_length"]/2-p["board_end_clearance"],p["board_length"]/2+p["board_end_clearance"]]}


def pcb_guard(p,d):
    need(p["rail_width"]>=10 and p["rail_height"]>=12,"PCB rails are too small")
    need(p["base_bar_height"]>=4.8 and p["guide_wall"]>=4.8 and p["carriage_plate"]>=5,
         "PCB structure below supported section sizes")
    need(.2<=p["slide_clearance"]<=.6,"Rail sliding clearance outside supported range")
    need(p["guide_depth"]>=p["nut_af"]+2*p["nut_fit"]+4,"Nut pocket leaves inadequate guide height")
    need(p["guide_wall"]-p["nut_depth"]>=2,"Nut back wall is too thin")
    need(p["nut_depth"]>=p["nut_thickness"]+.25,"Nut recess is too shallow")
    need(p["bolt_clearance_d"]>=p["bolt_diameter"]+.4,"Bolt clearance is too small")
    need((p["nut_af"]+2*p["nut_fit"]-p["bolt_clearance_d"])/2>=1.3,
         "Exposed nut seat annulus is below the 1.3 mm face-feature minimum")
    need(p["post_rise"]-p["component_drop"]>=2,"Board underside envelope reaches the carriage")
    need(p["component_edge_keepout"]>=p["ledge_depth"]-p["board_end_clearance"]+2,
         "Board components approach the edge rests")
    need(d["post_y"]-p["post_width"]/2>=8,"Board edge rests overlap at the centre")
    need(p["board_length"]>=p["carriage_length"]+2,"PCB carriages overlap at the selected board length")
    need(max(abs(x) for x in d["end_centres"])<=d["travel_half"],"Board length exceeds collision-free carriage travel")
    need(p["carriage_length"]/2>=p["post_back"]+2,"Board post overhangs carriage")
    need(d["carriage_bottom_z"]>=3,"Guide cheeks approach the desktop")
    need(p["rail_length"]<=240 and 2*d["outer_y"]<=240,"PCB footprint exceeds this print envelope")
    need(p["thumb_head_diameter"]/2<=d["carriage_bottom_z"]+p["guide_depth"]/2-1,
         "Thumb screw head approaches desktop")


def pcb_carriage(p,d):
    q=p["carriage_length"];g=p["guide_depth"]
    pieces=[block(q,2*d["outer_y"],p["carriage_plate"],z=g)]
    for cy in (-d["rail_y"],d["rail_y"]):
        for side in (-1,1):
            pieces.append(block(q,p["guide_wall"],g+.05,y=cy+side*(d["slot_half"]+p["guide_wall"]/2)))
    body=join(*pieces)
    for sign in (-1,1):
        inner=sign*(d["rail_y"]+d["slot_half"])
        body=body.cut(hex_prism(p["nut_af"]+2*p["nut_fit"],p["nut_depth"],
                                y=inner,z=g/2,axis="y",sign=sign))
        body=body.cut(cylinder(p["bolt_clearance_d"]/2,p["guide_wall"]+2,
                              (0,inner-sign,g/2),(0,sign,0)))
    for y in (-d["post_y"],d["post_y"]):
        body=body.cut(cylinder(p["bolt_clearance_d"]/2,p["carriage_plate"]+2,
                              (-p["post_bolt_back"],y,g-1)))
    return body.clean()


def pcb_post(p):
    length=p["post_back"]+p["ledge_depth"]
    cx=(p["ledge_depth"]-p["post_back"])/2
    body=block(length,p["post_width"],p["post_rise"],x=cx,corner=.8)
    body=join(body,block(p["post_back"],p["post_width"],p["post_stop_height"]+.05,
                          x=-p["post_back"]/2,z=p["post_rise"]-.05,corner=.8))
    h=p["post_rise"]+p["post_stop_height"]
    body=body.cut(cylinder(p["bolt_clearance_d"]/2,h+2,(-p["post_bolt_back"],0,-1)))
    body=body.cut(hex_prism(p["nut_af"]+2*p["nut_fit"],p["nut_depth"]+1,
                            x=-p["post_bolt_back"],z=h-p["nut_depth"]))
    return body.clean()


def pcb_cradle(p):
    d=pcb_layout(p);pcb_guard(p,d)
    rail=block(p["rail_length"],p["rail_width"],p["rail_height"],y=d["rail_y"],corner=1.5)
    rail2=block(p["rail_length"],p["rail_width"],p["rail_height"],y=-d["rail_y"],corner=1.5)
    pieces=[rail,rail2]
    for x in (-p["rail_length"]/2+p["end_bar_width"]/2,p["rail_length"]/2-p["end_bar_width"]/2):
        pieces.append(block(p["end_bar_width"],2*d["rail_y"]+p["rail_width"],p["base_bar_height"],x=x,corner=1.5))
    base=join(*pieces)
    carriage,h=upside_down(pcb_carriage(p,d))
    poses=[pose(d["end_centres"][0],0,d["carriage_bottom_z"]+h,rx=180),
           pose(d["end_centres"][1],0,d["carriage_bottom_z"]+h,rx=180,rz=180)]
    posts=[pose(x,y,d["carriage_top_z"],rz=rz) for x,rz in zip(d["end_centres"],[0,180])
           for y in (-d["post_y"],d["post_y"])]
    hardware={"side_clamps":{"quantity":4,"bolt_diameter_mm":p["bolt_diameter"],"under_head_length_mm":p["thumb_bolt_length"],
                             "head_diameter_envelope_mm":p["thumb_head_diameter"],"nut_af_mm":p["nut_af"],"nut_thickness_mm":p["nut_thickness"]},
              "post_fasteners":{"quantity":4,"bolt_diameter_mm":p["bolt_diameter"],"under_head_length_mm":p["post_bolt_length"],
                                "head_diameter_envelope_mm":p["post_bolt_head_diameter"],"head_height_mm":p["post_bolt_head_height"],
                                "nut_af_mm":p["nut_af"],"nut_thickness_mm":p["nut_thickness"]}}
    return [part("rail-base",base,"Open twin-rail base; side bolts clamp rails without printed threads",critical=[p["base_bar_height"],p["rail_height"]],
                 mechanism=d,hardware_is_measured_assumption=hardware,
                 use="Cold, unpowered inspection and light assembly; no soldering-temperature or ESD qualification"),
            part("sliding-carriage",carriage,"Two independent guided carriages; supplied crown-down for printing",poses,
                 [p["carriage_plate"],h-p["guide_depth"]/2-(p["nut_af"]+2*p["nut_fit"])/2,
                  h-p["guide_depth"]/2+(p["nut_af"]+2*p["nut_fit"])/2,h],
                 assembly_instruction="Rotate X180; rotate the right carriage Z180. Install nuts from the open rail channels before fitting.",
                 support_policy=SIDE_CLAMP_SUPPORT_POLICY,
                 hardware_is_measured_assumption=hardware),
            part("board-edge-rest",pcb_post(p),"Four bolted edge rests; backside components stay above the crossbars",posts,
                 [p["post_rise"],p["post_rise"]+p["post_stop_height"]-p["nut_depth"],p["post_rise"]+p["post_stop_height"]],
                 hardware_is_measured_assumption=hardware)]


def clamp_window(width,bottom,straight,wall,centre=0):
    points=[(-width/2,bottom),(width/2,bottom),(width/2,bottom+straight),
            (0,bottom+straight+width/2),(-width/2,bottom+straight)]
    return cq.Workplane("XZ").polyline(points).close().extrude(wall+2,both=True).val().translate((centre,-wall/2,0))


def gusset_y(x,p,width=None):
    w=p["fence_thickness"];r=p["outside_reach"];f=p["floor"];h=p["fence_height"]
    points=[(-r,f-.05),(-w+.05,f-.05),(-w+.05,f+h)]
    return cq.Workplane("YZ").polyline(points).close().extrude((width or p["rib_width"])/2,both=True).val().translate((x,0,0))


def corner_guard(p):
    need(p["floor"]>=6 and p["fence_thickness"]>=6 and p["rib_width"]>=5,
         "Clamp fixture structural sections are too small")
    need(p["floor"]-p["glue_channel_depth"]>=4.8,"Glue escape channel leaves inadequate floor")
    need(p["window_bottom"]>=4,"Clamp window leaves inadequate lower wall")
    roof=p["window_bottom"]+p["window_straight_height"]+p["window_width"]/2
    need(p["fence_height"]-roof>=6,"Clamp window roof leaves inadequate upper wall")
    xs=sorted(p["clamp_stations"])
    need(min(b-a-p["window_width"] for a,b in zip(xs,xs[1:]))>=8,
         "Clamp windows leave thin wall posts")
    need(xs[0]-p["window_width"]/2>=p["corner_relief_radius"]+6 and xs[-1]+p["window_width"]/2<=p["arm_length"]-8,
         "Clamp window approaches a corner or end")
    need(p["jaw_width"]+2<=p["window_width"] and p["jaw_height"]<=p["window_straight_height"]-1,
         "Declared access jaw cannot pass the rectangular window zone")


def corner_fixture(p):
    corner_guard(p);l=p["arm_length"];o=p["outside_reach"];inside=p["inside_landing"];f=p["floor"];w=p["fence_thickness"]
    base=join(block(l+o,o+inside,f,(l-o)/2,(inside-o)/2,corner=3),
              block(o+inside,l+o,f,(inside-o)/2,(l-o)/2,corner=3))
    wall=block(l+w,w,p["fence_height"]+.05,(l-w)/2,-w/2,f-.05)
    second=wall.rotate((0,0,0),(0,0,1),90).mirror("YZ")
    body=join(base,wall,second)
    for x in p["rib_stations"]:
        rib=gusset_y(x,p)
        body=join(body,rib,rib.rotate((0,0,0),(0,0,1),90).mirror("YZ"))
    for x in p["clamp_stations"]:
        cut=clamp_window(p["window_width"],f+p["window_bottom"],p["window_straight_height"],w,x)
        body=body.cut(cut).cut(cut.rotate((0,0,0),(0,0,1),90).mirror("YZ"))
    body=body.cut(cylinder(p["corner_relief_radius"],f+p["fence_height"]+2,(0,0,-1)))
    channel=block(l+2,p["glue_channel_width"],p["glue_channel_depth"]+1,
                  l/2,p["glue_channel_width"]/2,f-p["glue_channel_depth"])
    body=body.cut(channel).cut(channel.rotate((0,0,0),(0,0,1),90).mirror("YZ")).clean()
    return [part("corner-fixture",body,"Ribbed orthogonal fences, external clamp access, corner relief and glue escape channels",
                 critical=[f-p["glue_channel_depth"],f,f+p["window_bottom"],f+p["window_bottom"]+p["window_straight_height"],
                           f+p["window_bottom"]+p["window_straight_height"]+p["window_width"]/2,f+p["fence_height"]],
                 actual_angle_is_unqualified_until_measured=True,
                 clamp_access_envelope_mm=[p["jaw_width"],p["jaw_depth"],p["jaw_height"]])]


def coupons(p):
    rest_guard(p);count=len(p["coupon_clearances"]);length=26*count+10
    gauge=block(length,38,p["coupon_height"],corner=3)
    centres=[]
    for i,c in enumerate(p["coupon_clearances"]):
        x=-length/2+18+26*i;centres.append(x)
        gauge=gauge.cut(block(21,30,p["coupon_height"],x,0,p["floor"],1.5)).cut(seat(x,0,p,c))
    hardware=block(80,28,8,corner=3)
    for x,diameter,af in zip([-24,0,24],p["gauge_bolt_holes"],p["gauge_nut_pockets"]):
        hardware=hardware.cut(cylinder(diameter/2,10,(x,0,-1)))
        hardware=hardware.cut(hex_prism(af,p["nut_depth"]+1,x=x,z=8-p["nut_depth"]))
    q=p["window_coupon"];f=q["floor"];w=q["fence_thickness"]
    section=join(block(42,2*q["outside_reach"],f,corner=2),
                 block(42,w,q["fence_height"]+.05,y=-w/2,z=f-.05),
                 gusset_y(-16,q),gusset_y(16,q))
    section=section.cut(clamp_window(q["window_width"],f+q["window_bottom"],q["window_straight_height"],w)).clean()
    # The small clamp coupon is a true crop of the production carriage helper,
    # with its entire interface parameter set bound in this variant's JSON.
    c=p["side_clamp"];d=pcb_layout(c);pcb_guard(c,d)
    need(18<=p["side_section_length"]<=c["carriage_length"],"Clamp coupon length is outside the representative range")
    need(p["side_rail_length"]>=p["side_section_length"]+12,"Coupon rail has inadequate travel")
    need(0<p["side_travel_half"]<=(p["side_rail_length"]-p["side_section_length"])/2-2,
         "Coupon travel approaches the rail-end bevel")
    width=2*(d["slot_half"]+c["guide_wall"]);height=d["carriage_local_top"]
    clamp=pcb_carriage(c,d).intersect(block(p["side_section_length"],width,height+2,y=d["rail_y"],z=-1))
    clamp=clamp.translate((0,-d["rail_y"],0)).clean();clamp,height=upside_down(clamp)
    rail=block(p["side_rail_length"],c["rail_width"],c["rail_height"],corner=1.5)
    clamp_layers=[c["carriage_plate"],height-c["guide_depth"]/2-(c["nut_af"]+2*c["nut_fit"])/2,
                  height-c["guide_depth"]/2+(c["nut_af"]+2*c["nut_fit"])/2,height]
    return [part("seat-gauge",gauge.clean(),"Four real locating sockets, clearances increase left to right",
                 critical=[p["floor"]-p["seat_depth"],p["floor"],p["coupon_height"]],
                 clearance_each_side_mm=p["coupon_clearances"]),
            part("rest-gauge",rest_geometry(p),"Actual stock-rest mechanism for the socket coupon",
                 [pose(centres[1],0,p["floor"]-p["seat_depth"])],rest_layers(p)),
            part("hardware-gauge",hardware.clean(),"Three measured-bolt and hex-nut fits; hardware is not supplied",
                 [pose(0,60,0)],[8-p["nut_depth"],8],bolt_holes_mm=p["gauge_bolt_holes"],nut_pockets_af_mm=p["gauge_nut_pockets"]),
            part("window-section",section,"Full-height gabled access window and gusset print section",
                 [pose(90,0,0)],[f,f+q["window_bottom"],f+q["window_bottom"]+q["window_straight_height"],
                                f+q["window_bottom"]+q["window_straight_height"]+q["window_width"]/2]),
            part("side-clamp-section",clamp,"Actual single-channel crop of the crown-down carriage; horizontal hardware and support-removal test",
                 [pose(90,60,d["carriage_bottom_z"]+height,rx=180)],clamp_layers,
                 support_policy=SIDE_CLAMP_SUPPORT_POLICY,interface_parameters=c,
                 section_length_mm=p["side_section_length"],
                 assembly_instruction="Invert X180 onto the mating coupon rail. Install one measured side nut/screw only after support removal."),
            part("mating-rail",rail,"Short actual rail profile for the carriage-section fit and bearing test",
                 [pose(90,60,0)],[c["rail_height"]],
                 support_policy="Print base-down as exported; no supports are intended for the upright rail.",
                 interface_parameters=c,rail_length_mm=p["side_rail_length"],trial_travel_half_mm=p["side_travel_half"])]


def build(variant, params):
    functions={"square-fork-nest":square_nest,"micrometer-frame-cradle":micrometer_cradle,
               "pcb-slide-cradle":pcb_cradle,"corner-clamp-fixture":corner_fixture,
               "fit-and-window-coupons":coupons}
    need(variant in functions, f"Unknown measurement fixture: {variant}")
    return functions[variant](params)


def validate_exports(variant,params,directory):
    import importlib.util
    from pathlib import Path
    path=Path(__file__).with_name("verification.py")
    spec=importlib.util.spec_from_file_location("measurement_fixture_verification",path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module.run(variant,params,Path(directory))
