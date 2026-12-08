"""Bench Service Systems: four useful mechanisms and representative coupons.

Editable source is this file plus each params.json. Millimetres; X width, +Y
rear, +Z print-up. Each export rests on Z=0. Assembly poses rotate about the
exported origin X, then Y, then Z, followed by translation. Configured spool,
cable and sheet envelopes are assumptions, not manufacturer measurements.
"""
from __future__ import annotations
import importlib.util
import math
from pathlib import Path
import cadquery as cq
from shapely.geometry import Polygon, box as polygon_box
from shapely.geometry.polygon import orient

VARIANTS = ["pour-sort-pan", "spool-payout-cradle", "cable-loom-stand",
            "abrasive-sheet-folio", "interface-coupons", "axle-fit-coupon", "pour-section"]
PRODUCTS = VARIANTS[:4]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def rect_profile(width, depth, corners):
    a,b=width/2,depth/2
    bl,br,tr,tl=corners
    require(min(corners)>0 and max(corners)<min(width,depth)/2,
            "Footprint corner cuts must fit within half the short dimension")
    return [(-a+bl,-b),(a-br,-b),(a,-b+br),(a,b-tr),
            (a-tr,b),(-a+tl,b),(-a,b-tl),(-a,-b+bl)]


def offset(points,distance):
    value=orient(Polygon(points).buffer(distance,join_style="mitre"),sign=1)
    require(value.geom_type=="Polygon" and value.is_valid and not value.is_empty,
            "Offset collapses or disconnects the profile")
    result=list(value.exterior.coords)[:-1]
    first=min(range(len(result)),key=lambda i:(result[i][0]-points[0][0])**2+(result[i][1]-points[0][1])**2)
    return result[first:]+result[:first]


def wire(points,z=0):
    return cq.Workplane("XY",origin=(0,0,z)).polyline(points).close().val()


def prism(points,height,z=0):
    return cq.Solid.extrudeLinear(wire(points,z),[],cq.Vector(0,0,height))


def loft(sections):
    return cq.Solid.makeLoft([wire(points,z) for z,points in sections],ruled=True)


def box(w,d,h,z=0,x=0,y=0):
    return cq.Workplane("XY").box(w,d,h,centered=(True,True,False)).val().translate((x,y,z))


def xz_prism(points,depth,y=0):
    return cq.Workplane("XZ").polyline(points).close().extrude(depth).val().translate((0,y+depth/2,0))


def yz_prism(points,width,x=0):
    return cq.Workplane("YZ").polyline(points).close().extrude(width).val().translate((x-width/2,0,0))


def fuse(values):
    result=values[0]
    for item in values[1:]:
        result=result.fuse(item)
    return result.clean()


def pose(translate=(0,0,0),rotate=(0,0,0)):
    return {"translate_mm":list(translate),"rotate_xyz_deg":list(rotate)}


def part(name,shape,purpose,poses=None,**metadata):
    return {"name":name,"shape":shape.clean(),"metadata":{
        "purpose":purpose,"physical_status":"Unprinted; fit, flow, loads and stability provisional",
        "print_orientation":"As exported: flat face or foot on Z=0; +Z upward",
        "nozzle_start_mm":0.6,"layer_start_mm":0.24,
        "supports":"Not intended; inspect actual slicer output for the retained orientation",
        "assembly_poses":poses or [pose()],"quantity":len(poses) if poses else 1,**metadata}}


def _pan_profiles(p):
    half=p["width"]/2-p["wall"];rear=p["rear_y"]-p["wall"]
    neck,tip,r=p["throat_start_y"],p["spout_end_y"],p["throat_width"]/2
    c=p["rear_corner"]
    inside=[(-r,tip),(r,tip),(r,neck),(half,p["funnel_start_y"]),
            (half,rear-c),(half-c,rear),(-half+c,rear),(-half,rear-c),
            (-half,p["funnel_start_y"]),(-r,neck)]
    outer=Polygon(offset(inside,p["wall"])).intersection(polygon_box(-1000,tip,1000,1000))
    require(outer.geom_type=="Polygon" and outer.is_valid,"Invalid pour outline")
    outer=list(orient(outer,sign=1).exterior.coords)[:-1]
    flow=list(inside);flow[0]=(-r,tip-5);flow[1]=(r,tip-5)
    return inside,outer,flow


def _pour_shape(p):
    require(p["wall"]>=3.2 and p["floor"]>=4.2,
            "Pan structural walls must be at least 3.2 mm and floor at least 4.2 mm")
    require(16<=p["throat_width"]<=p["width"]*.35,
            "Pour throat must be useful and narrower than the sorting basin")
    require(p["spout_end_y"]+18<=p["throat_start_y"]<p["funnel_start_y"]-20<p["rear_y"]-35,
            "Pour spout needs a straight throat and a substantial converging funnel")
    require(p["height"]>=p["spout_height"]>=p["floor"]+8,
            "Spout cheeks must retain at least 8 mm above the floor")
    require(0<=p["rear_floor_rise"]<=8 and p["height"]>=p["floor"]+p["rear_floor_rise"]+12,
            "Sorting basin needs usable retaining height above its sloping floor")
    require(1.3<=p["foot_flare"]<=p["floor"] and p["rib_width"]>=4,
            "Pan foot/rib dimensions are outside the admitted robust range")
    require(0<p["assessment_item_diameter"]<=p["throat_width"]-6,
            "Assessed item diameter needs at least 6 mm total throat clearance")
    inside,outer,flow=_pan_profiles(p)
    foot_poly=Polygon(offset(outer,p["foot_flare"])).intersection(polygon_box(-1000,p["spout_end_y"],1000,1000))
    foot=list(orient(foot_poly,sign=1).exterior.coords)[:-1]
    body=prism(outer,p["height"])
    shoulder=loft([(0,foot),(p["floor"]-p["foot_flare"],foot),(p["floor"],outer)])
    body=body.fuse(shoulder)
    for side in (-1,1):
        for y in p["rib_y"]:
            x0=p["width"]/2-.3;x1=x0+p["rib_projection"]
            rib=xz_prism([(x0,0),(x1,0),(x1,6),(x0+1.3,p["height"]-5),(x0,p["height"]-3)],p["rib_width"],y)
            if side<0:rib=rib.mirror("YZ")
            body=body.fuse(rib)
    tip=p["spout_end_y"];shoulder_y=p["throat_start_y"]+16
    height_mask=yz_prism([(tip-10,-1),(p["rear_y"]+20,-1),
                         (p["rear_y"]+20,p["height"]+1),(shoulder_y,p["height"]),
                         (tip,p["spout_height"]),(tip-10,p["spout_height"])],p["width"]+40)
    body=body.intersect(height_mask)
    slope=p["rear_floor_rise"]/(p["rear_y"]-p["wall"]-tip)
    ymax=p["rear_y"]+10;ymin=tip-10
    ramp=yz_prism([(ymin,p["floor"]+slope*(ymin-tip)),(ymax,p["floor"]+slope*(ymax-tip)),
                   (ymax,p["height"]+10),(ymin,p["height"]+10)],p["width"]+40)
    cavity=prism(flow,p["height"]+12).intersect(ramp)
    return body.cut(cavity).clean()


def _pour(p):
    return [part("pour-sort-pan",_pour_shape(p),
                 "Faceted sorting basin with a continuous sloped floor, converging funnel and open pour throat",
                 critical_z_mm=[p["floor"],p["floor"]+p["rear_floor_rise"],p["spout_height"],p["height"]],
                 colour="#b56b34",design_class="product",
                 loading_assumptions={"contents_g":p["assessment_contents_g"],
                    "item_diameter_mm":p["assessment_item_diameter"],
                    "scope":"Manual desktop sorting and tilted pouring; no metering, flow or carry rating"})]


def _spool_dims(p):
    d=p["axle_af"];gap=p["spool_width"]+2*p["spool_side_clearance"]
    tower_x=(gap+p["tower_thickness"])/2
    notch_x=tower_x+p["tower_thickness"]/2+p["keeper_offset"]
    length=2*(notch_x+p["axle_end_margin"])
    return {"tower_x":tower_x,"notch_x":notch_x,"axle_length":length,
            "seat_z":p["axis_height"]-d/2,"tower_top":p["axis_height"]+d/2+6,"spool_gap":gap}


def _octagon(af):
    a=af/2;b=a*(math.sqrt(2)-1)
    return [(-b,0),(b,0),(a,a-b),(a,a+b),(b,2*a),(-b,2*a),(-a,a+b),(-a,a-b)]


def _axle(p,dims):
    bar=yz_prism(_octagon(p["axle_af"]),dims["axle_length"])
    notch_length=p["keeper_thickness"]+2*p["keeper_axial_clearance"]
    for x in (-dims["notch_x"],dims["notch_x"]):
        for side in (-1,1):
            cut=box(notch_length,20,p["axle_af"]+4,-2,x,side*(p["notch_width"]/2+10))
            bar=bar.cut(cut)
    return bar.clean()


def _keeper(p):
    w,h=p["keeper_width"],p["keeper_height"]
    outline=[(-w/2,0),(w/2,0),(w/2,h-3),(w/2-3,h),(-w/2+3,h),(-w/2,h-3)]
    body=prism(outline,p["keeper_thickness"])
    slot=p["notch_width"]+2*p["keeper_side_clearance"]
    cutter=box(slot,p["axle_af"]+2,p["keeper_thickness"]+2,-1,y=(p["axle_af"]-2)/2)
    return body.cut(cutter).clean()


def _spool(p):
    d=_spool_dims(p)
    require(p["axle_af"]>=8,"Manual spool axle AF must be at least 8.0 mm")
    require(p["base_thickness"]>=5.4 and p["tower_thickness"]>=6 and p["buttress_width"]>=5.4,
            "Spool load regions require a substantial base, towers and buttresses")
    require(.2<=p["cradle_clearance"]<=.8 and .2<=p["keeper_side_clearance"]<=.6,
            "Spool sliding interfaces need qualified positive clearance")
    require(.2<=p["keeper_axial_clearance"]<=.6 and p["keeper_thickness"]>=3.2,
            "Keeper axial fit or plate thickness is outside the admitted range")
    require(p["notch_width"]>=p["axle_af"]*.6 and p["notch_width"]+2*p["keeper_side_clearance"]<p["axle_af"]-1.3,
            "Keeper must fit the end notch while remaining captured by substantial axle shoulders")
    require(p["keeper_width"]>=p["notch_width"]+2*p["keeper_side_clearance"]+10 and p["keeper_height"]>=p["axle_af"]+8,
            "Keeper needs substantial legs and roof")
    require(p["spool_hub_diameter"]>=p["axle_af"]/math.cos(math.pi/8)+2,
            "Spool hub must clear the complete octagonal axle envelope by at least 2 mm")
    require(10<=p["spool_width"] and 10<p["spool_diameter"]<=110 and 0<p["assessment_spool_mass_g"]<=500,
            "This compact manual cradle is scoped to small wire/solder spools, not heavy reels")
    conservative_sag=p["spool_hub_diameter"]/2-p["axle_af"]/2
    require(p["axis_height"]-p["spool_diameter"]/2-conservative_sag-p["base_thickness"]>=3.6,
            "Spool lower envelope crowds the base after conservative hub sag")
    require(p["base_width"]>=d["axle_length"]+6 and p["base_depth"]>=p["spool_diameter"]+16,
            "Spool footprint must extend beyond the axle and rotating spool envelope")
    require(p["tower_depth"]>=p["axle_af"]+2*p["cradle_clearance"]+12,
            "Open U-cradle cheeks must retain at least 6 mm")
    require(p["spool_side_clearance"]>=2 and p["keeper_offset"]>=5 and p["axle_end_margin"]>=6,
            "Spool flange, keeper and axle-end access require positive room")
    base=prism(rect_profile(p["base_width"],p["base_depth"],[10]*4),p["base_thickness"])
    for x in (-d["tower_x"],d["tower_x"]):
        tower=box(p["tower_thickness"],p["tower_depth"],d["tower_top"]-p["base_thickness"],p["base_thickness"],x)
        slot=box(p["tower_thickness"]+2,p["axle_af"]+2*p["cradle_clearance"],d["tower_top"]+5,d["seat_z"],x)
        tower=tower.cut(slot)
        braces=[]
        for side in (-1,1):
            b=yz_prism([(p["tower_depth"]/2-.2,p["base_thickness"]),(p["base_depth"]/2-7,p["base_thickness"]),
                        (p["tower_depth"]/2-.2,d["tower_top"]-3)],p["buttress_width"],x)
            if side<0:b=b.mirror("XZ")
            braces.append(b)
        base=fuse([base,tower,*braces])
    keeper_poses=[pose((x-p["keeper_thickness"]/2,0,d["seat_z"]),(90,0,90)) for x in (-d["notch_x"],d["notch_x"])]
    return [part("spool-cradle-base",base,"Broad-foot braced manual spool stand with open flat-bottom U-cradles",
                 colour="#596b72",design_class="product_base",critical_z_mm=[p["base_thickness"],d["seat_z"],d["tower_top"]],
                 loading_assumptions={"spool_mass_g":p["assessment_spool_mass_g"],"pull_force_n":p["assessment_pull_force_n"],
                     "scope":"Stationary manual wire/solder payout; no hot tooling, powered feed or reel load rating"}),
            part("spool-axle",_axle(p,d),"Horizontal-print octagonal axle with a broad flat bearing and two keeper notches",
                 [pose((0,0,d["seat_z"]))],colour="#b97942",design_class="product_component",
                 critical_z_mm=[p["axle_af"]*(1-1/math.sqrt(2)),p["axle_af"]/2,p["axle_af"]],
                 assembly_order="Thread loose spool onto axle, lower axle into both cradles, then drop on both keepers"),
            part("spool-keeper",_keeper(p),"Removable open-bottom retaining plate; lift before removing the axle",keeper_poses,
                 colour="#426f7b",design_class="product_component",critical_z_mm=[p["keeper_thickness"]])]


def _strut(a,b,width,depth):
    dx,dz=b[0]-a[0],b[1]-a[1];length=math.hypot(dx,dz)
    ux,uz=-dz/length*width/2,dx/length*width/2
    return xz_prism([(a[0]+ux,a[1]+uz),(a[0]-ux,a[1]-uz),(b[0]-ux,b[1]-uz),(b[0]+ux,b[1]+uz)],depth)


def _comb_root(p):
    return rect_profile(p["comb_width"],p["comb_thickness"],p["root_corners"])


def _cable(p):
    slots=[d+2*p["cable_radial_clearance"] for d in p["cable_diameters"]]
    require(len(slots)>=3 and min(p["cable_diameters"])>=2,"Use at least three useful measured cable channels")
    require(p["slot_pitch"]-max((a+b)/2 for a,b in zip(slots,slots[1:]))>=5,
            "Adjacent cable slots must retain at least 5.0 mm of top ligament")
    require(p["comb_width"]>=(len(slots)-1)*p["slot_pitch"]+max(slots)+16,
            "Cable outer teeth need at least 8 mm each")
    require(p["comb_thickness"]>=6.4 and p["strut_width"]>=8 and p["post_width"]>=10,
            "Cable comb frame needs substantial plate, struts and end posts")
    require(p["rail_height"]>=p["slot_depth"]+6 and p["slot_depth"]>=max(slots)+6,
            "Cable pockets need retaining depth and a 6 mm rail beneath")
    require(p["seat_depth"]>=12 and p["base_floor"]>=5.4 and .25<=p["clearance"]<=.7,
            "Cable comb needs deep positive-clearance gravity seating and a substantial floor")
    require(p["base_depth"]>=80 and p["base_margin"]>=8 and p["receiver_wall"]>=6,
            "Cable stand needs a broad desktop foot and robust receiver walls")
    require(25<=p["comb_height"]-p["rail_height"]-p["seat_depth"],"Comb frame has no useful truss space")
    root=_comb_root(p);h=p["comb_height"];seat=p["seat_depth"];t=p["comb_thickness"];rail_z=h-p["rail_height"]
    values=[prism(root,seat),box(p["comb_width"],t,p["rail_height"],rail_z)]
    for side in (-1,1):
        x=side*(p["comb_width"]-p["post_width"])/2
        values.append(box(p["post_width"],t,h-seat,seat,x))
        # Bury both end caps in the adjoining rails. A cap centred above the
        # lower root leaves a narrow triangular neck between window cuts.
        values.append(_strut((side*(p["comb_width"]/2-p["post_width"]),seat-4),(side*12,rail_z+4),p["strut_width"],t))
    values.append(box(p["centre_post_width"],t,rail_z-seat+2,seat))
    comb=fuse(values)
    for i,d in enumerate(slots):
        x=(i-(len(slots)-1)/2)*p["slot_pitch"];z=h-p["slot_depth"]+d/2
        cut=cq.Solid.makeCylinder(d/2,t+4,cq.Vector(x,-t/2-2,z),cq.Vector(0,1,0))
        comb=comb.cut(cut.fuse(box(d,t+4,h+5,z,x)))
    printed=comb.clean().rotate((0,0,0),(1,0,0),-90).translate((0,0,t/2))
    fw=p["comb_width"]+2*p["base_margin"];fd=p["base_depth"];floor=p["base_floor"]
    base=prism(rect_profile(fw,fd,[10]*4),floor)
    base=base.fuse(prism(offset(root,p["clearance"]+p["receiver_wall"]),seat+1,floor-1))
    extent=t/2+p["clearance"]+p["receiver_wall"]
    for x in (-fw/3,0,fw/3):
        for sign in (-1,1):
            brace=yz_prism([(extent-.2,floor),(fd/2-6,floor),(extent-.2,floor+seat-1)],8,x)
            if sign<0:brace=brace.mirror("XZ")
            base=base.fuse(brace)
    socket=prism(offset(root,p["clearance"]),seat+3,floor)
    lead=loft([(floor+seat-p["lead"],offset(root,p["clearance"])),
               (floor+seat+.1,offset(root,p["clearance"]+p["lead"]+.1))])
    base=base.cut(socket.fuse(lead)).clean()
    return [part("cable-loom-foot",base,"Broad faceted foot with braced keyed gravity receiver",
                 colour="#596b72",design_class="product_base",critical_z_mm=[floor,floor+seat-p["lead"],floor+seat]),
            part("cable-loom-comb",printed,"Removable trussed comb with six open-loading rounded cable channels",
                 [pose((0,t/2,floor),(90,0,0))],colour="#337383",design_class="product_component",
                 critical_z_mm=[min(p["root_corners"]),max(p["root_corners"]),t],
                 loading_assumptions={"cable_mass_each_g":p["assessment_cable_mass_each_g"],
                    "pull_force_n":p["assessment_pull_force_n"],
                    "scope":"Drape light cables with balanced tails; no clamp, pull-strain relief or carry rating"})]


def _folio_dims(p):
    w=p["sheet_width"]+2*p["sheet_side_clearance"]
    pitch=p["stack_thickness"]+p["bay_clearance"]+p["divider_thickness"]
    h=p["seat_depth"]+p["sheet_height"]-p["exposed_sheet_height"]
    return {"width":w,"pitch":pitch,"height":h,
            "depth":p["grade_bays"]*pitch+p["divider_thickness"]+2*p["end_margin"],
            "centres":[(i-p["grade_bays"]/2)*pitch for i in range(p["grade_bays"]+1)]}


def _folio_root(p,d):
    return rect_profile(d["width"],p["divider_thickness"],p["root_corners"])


def _folio(p):
    require(2<=p["grade_bays"]<=6 and isinstance(p["grade_bays"],int),"Folio supports two to six useful grade bays")
    require(p["divider_thickness"]>=3.2 and p["base_floor"]>=4.8 and p["seat_depth"]>=10,
            "Folio leaves, floor and seating depth are below the admitted structural minimum")
    require(30<=p["exposed_sheet_height"]<=p["sheet_height"]*.5,
            "Folio must expose at least 30 mm of usable sheet edge without losing most support")
    require(50<=p["sheet_width"]<=190 and 70<=p["sheet_height"]<=210,
            "Use measured cut sheets within this desktop folio envelope")
    require(p["stack_thickness"]>=3 and p["bay_clearance"]>=2 and p["sheet_side_clearance"]>=5,
            "Abrasive stacks need useful bay thickness and finger/edge clearance")
    require(.25<=p["clearance"]<=.7 and p["lead"]<=.5,
            "Folio separator fit must remain a small positive sliding clearance")
    require(p["rib_width"]>=3.2 and p["rib_projection"]>=1.3 and p["rib_width"]<=p["sheet_side_clearance"]-1.4,
            "Folio edge ribs must remain substantial and outside the measured sheet width")
    require(0<p["base_ledge_projection"]<=4,
            "Folio base ledge projection must be positive and within the compact foot envelope")
    d=_folio_dims(p);w=d["width"];t=p["divider_thickness"];h=d["height"];seat=p["seat_depth"]
    require(h>=seat+50 and p["end_margin"]>=10,"Folio needs a useful leaf and broad end foot")
    root=_folio_root(p,d)
    upper=[(-w/2,seat),(w/2,seat),(w/2,h-8),(w/2-8,h),(-w/2+8,h),(-w/2,h-8)]
    divider=prism(root,seat).fuse(xz_prism(upper,t))
    for side in (-1,1):
        divider=divider.fuse(box(p["rib_width"],p["rib_projection"],h-seat-10,
                                seat+2,side*(w-p["rib_width"])/2,t/2+p["rib_projection"]/2))
    tab_w,tab_h=p["label_tab_width"],p["label_tab_height"]
    tab=[(w/2-2,h-tab_h-8),(w/2+tab_w-2,h-tab_h-8),(w/2+tab_w,h-tab_h-6),
         (w/2+tab_w,h-10),(w/2+tab_w-2,h-8),(w/2-2,h-8)]
    divider=divider.fuse(xz_prism(tab,t)).clean()
    printed=divider.rotate((0,0,0),(1,0,0),90).translate((0,0,t/2))
    floor=p["base_floor"];height=floor+seat
    base=prism(rect_profile(w+2*p["receiver_wall"],d["depth"],[8]*4),height)
    for y in d["centres"]:
        straight=prism(offset(root,p["clearance"]),seat+3,floor).translate((0,y,0))
        lead=loft([(height-p["lead"],offset(root,p["clearance"])),
                   (height+.1,offset(root,p["clearance"]+p["lead"]+.1))]).translate((0,y,0))
        base=base.cut(straight.fuse(lead))
    for side in (-1,1):
        xx=side*(w/2+p["receiver_wall"])
        base=base.fuse(box(2*p["base_ledge_projection"],d["depth"]-20,floor,0,xx,0))
    poses=[pose((0,y-t/2,floor),(-90,0,0)) for y in d["centres"]]
    return [part("abrasive-folio-base",base,"Low faceted grade-file base with individual top-open separator sockets",
                 colour="#66737a",design_class="product_base",critical_z_mm=[floor,height-p["lead"],height],
                 sheet_envelope_mm=[p["sheet_width"],p["sheet_height"],p["stack_thickness"]]),
            part("abrasive-folio-divider",printed,"Removable smooth-faced leaf with outboard reinforcing ribs and a writable side tab",
                 poses,colour="#b7773a",design_class="product_component",
                 critical_z_mm=[min(p["root_corners"]),t,t+p["rib_projection"]],
                 loading_assumptions={"stack_mass_g_per_bay":p["assessment_stack_mass_g"],
                     "scope":"Upright dry cut abrasive sheets only; not a carrying case or precision reference"})]


def _interfaces(p):
    require(p["floor"]>=4.8 and p["height"]-p["floor"]>=10,"Coupon sockets need the actual seating depth")
    require(len(p["clearances"])==3 and min(p["clearances"])>0,"Provide three positive coupon clearances")
    require(p["pitch"]>=p["blade_width"]+2*max(p["clearances"])+8,"Coupon sockets need 8 mm inter-slot material")
    base=prism(rect_profile(p["width"],p["depth"],[6]*4),p["height"]);parts=[]
    for row,(name,thickness,corners) in enumerate([
        ("folio-fit-blade",p["folio_thickness"],p["folio_corners"]),
        ("comb-fit-blade",p["comb_thickness"],p["comb_corners"])]):
        root=rect_profile(p["blade_width"],thickness,corners)
        poses=[];y=(-1 if row==0 else 1)*p["row_pitch"]/2
        for i,c in enumerate(p["clearances"]):
            x=(i-1)*p["pitch"]
            base=base.cut(prism(offset(root,c),p["height"]+1,p["floor"]).translate((x,y,0)))
            poses.append(pose((x,y+thickness/2,p["floor"]),(90,0,0)))
        blade=prism(root,p["blade_height"]).rotate((0,0,0),(1,0,0),-90).translate((0,0,thickness/2))
        parts.append(part(name,blade,"Representative keyed separator/comb root for the three fit clearances",poses,
                          design_class="coupon",critical_z_mm=[min(corners),max(corners),thickness]))
    return [part("interface-fit-block",base,"Six measured full-profile sliding sockets, three per root thickness",
                 design_class="coupon",critical_z_mm=[p["floor"],p["height"]]),*parts]


def _axle_coupon(p):
    original=_spool(p["spool"]);dims=_spool_dims(p["spool"])
    centre=-dims["tower_x"];span=p["crop_width"]
    clip=box(span,p["crop_depth"],dims["tower_top"]+1,0,centre)
    base=original[0]["shape"].intersect(clip).translate((-centre,0,0)).clean()
    axle=original[1]["shape"].intersect(box(span,40,40,-1,centre)).translate((-centre,0,0)).clean()
    x=-dims["notch_x"]-centre-p["spool"]["keeper_thickness"]/2
    return [part("axle-seat-section",base,"Literal single-cradle crop for interface and print trials",
                 design_class="coupon",critical_z_mm=[p["spool"]["base_thickness"],dims["seat_z"],dims["tower_top"]]),
            part("axle-test-bar",axle,"Literal axle crop retaining its actual flat bearing and one keeper notch",
                 [pose((0,0,dims["seat_z"]))],design_class="coupon",critical_z_mm=[p["spool"]["axle_af"]]),
            part("axle-test-keeper",original[2]["shape"],"Unmodified actual retaining plate for the cropped axle",
                 [pose((x,0,dims["seat_z"]),(90,0,90))],design_class="coupon",critical_z_mm=[p["spool"]["keeper_thickness"]])]


def _pour_section(p):
    parent=p["pan"];y0=parent["spout_end_y"];y1=p["rear_crop_y"]
    result=_pour_shape(parent).intersect(box(p["crop_width"],y1-y0,parent["height"]+1,0,0,(y0+y1)/2)).translate((0,-y0,0)).clean()
    return [part("pour-throat-section",result,"Literal crop through the final lip, throat, cheeks, converging wall and sloping floor",
                 design_class="coupon",critical_z_mm=[parent["floor"],parent["spout_height"]],
                 limitation="Cut inspection faces are intentional; this crop is a coupon, not a separate sorting pan")]


def build(variant,params):
    require(variant in VARIANTS,"Unknown Bench Service Systems variant")
    return {"pour-sort-pan":_pour,"spool-payout-cradle":_spool,"cable-loom-stand":_cable,
            "abrasive-sheet-folio":_folio,"interface-coupons":_interfaces,
            "axle-fit-coupon":_axle_coupon,"pour-section":_pour_section}[variant](dict(params))


def validate_exports(variant,params,directory):
    path=Path(__file__).with_name("validate.py")
    spec=importlib.util.spec_from_file_location("bench_service_validation",path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module.validate(variant,params,Path(directory))
