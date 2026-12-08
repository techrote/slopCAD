"""Workshop tool docks: editable CadQuery solid models in millimetres.

Hex sections use the v15 lesson: one roll-aligned, continuously matched cutter,
with 7.0 mm AF defined normal to the bit axis. Exported-mesh validation lives in
validate.py; parameter guards are not manufacturing certification.
"""
from __future__ import annotations
import math
from pathlib import Path
import json
import cadquery as cq

VARIANTS = ["keyed-bit-cassette", "splayed-access-rail", "corner-service-dock", "drill-index", "fit-coupons"]
PRODUCT_VARIANTS = VARIANTS[:4]

def require(ok, message):
    if not ok:
        raise ValueError(message)

def block(width, depth, height, x=0, y=0, z=0):
    return cq.Workplane("XY").box(width, depth, height, centered=(True, True, False)).translate((x, y, z)).val()

def polygon_prism(points, height, z=0):
    return cq.Workplane("XY").polyline(points).close().extrude(height).translate((0, 0, z)).val()

def clipped_rectangle(width, depth, clip=2.5):
    x, y = width / 2, depth / 2
    return [(-x+clip,-y),(x-clip,-y),(x,-y+clip),(x,y-clip),(x-clip,y),(-x+clip,y),(-x,y-clip),(-x,-y+clip)]

def hex_xy(af, centre, z, floor, angle=0, direction=(0, 1), roll=30):
    """Exact horizontal intersection of an axis-normal regular hex prism."""
    ux, uy = direction
    n = math.hypot(ux, uy)
    ux, uy = (ux/n, uy/n) if n else (0, 1)
    a = math.radians(angle)
    sec = 1 / math.cos(a)
    shift = (z-floor)*math.tan(a)
    r = af / math.sqrt(3)
    result = []
    for i in range(6):
        t = math.radians(roll + i*60)
        x, y = r*math.cos(t), r*math.sin(t)
        d = x*ux + y*uy
        result.append((centre[0]+x+(sec-1)*d*ux+shift*ux,
                       centre[1]+y+(sec-1)*d*uy+shift*uy))
    return result

def loft_profiles(profiles):
    wires = [cq.Wire.makePolygon([cq.Vector(x,y,z) for x,y in points], close=True) for z, points in profiles]
    return cq.Solid.makeLoft(wires, ruled=True)

def hex_pocket(centre, height, p, angle=0, direction=(0,1), af=None):
    af = float(p["pocket_af_mm"] if af is None else af)
    floor = float(p["base_mm"])
    throat = float(p["exit_af_mm"])
    chamfer = float(p["mouth_chamfer_mm"])
    mouth = af + float(p["mouth_af_growth_mm"])
    taper = float(p["exit_taper_height_mm"])
    require(floor >= 2.4 and 0 < taper < floor, "Invalid pocket floor/taper")
    require(height-floor-chamfer >= 6, "Need at least 6 mm straight seating depth")
    require(abs(angle) <= 30, "This family admits at most 30 degree bit-axis tilt")
    require(0 < throat < af-1.3, "Bit support shoulder too small")
    sections = [(-1.0, throat), (floor-taper, throat), (floor, af),
                (height-chamfer, af), (height, mouth), (height+1, mouth)]
    cutter = loft_profiles([(z, hex_xy(w, centre, z, floor, angle, direction)) for z,w in sections])
    return cutter, {"kind":"hex", "centre_floor_xy_mm":list(centre), "floor_z_mm":floor,
                    "top_z_mm":height, "angle_degrees":angle, "direction_xy":list(direction),
                    "af_mm":af, "mouth_af_mm":mouth, "roll_degrees":30,
                    "chamfer_height_mm":chamfer, "exit_af_mm":throat,
                    "exit_taper_height_mm":taper}

def common_guards(p):
    require(float(p["minimum_surface_ligament_mm"]) >= 1.3, "Do not weaken the 1.3 mm exposed-face requirement")
    require(float(p["pocket_af_mm"]) >= 6.35, "Pocket AF smaller than nominal 1/4 inch bit")
    require(float(p["mouth_af_growth_mm"]) >= .4, "Useful lead-in required")
    require(float(p["mouth_chamfer_mm"]) >= .6, "Lead-in too shallow")
    require(float(p["edge_margin_mm"]) >= 3, "Exterior pocket margin must be at least 3 mm")

def part(name, shape, title, pockets=None, **metadata):
    return {"name":name, "shape":shape.clean(), "metadata":{
        "title":title, "units":"mm", "print_orientation":"As exported, flat base at Z=0",
        "material_starting_point":"PLA or PETG; dry indoor desktop storage",
        "physical_fit_status":"UNPRINTED; coupons and real tool measurements required",
        "design_load_assumption":"Stationary hand-tool storage only; no rated carrying or impact load",
        "minimum_surface_ligament_mm":1.3, "pockets":pockets or [], **metadata}, "features":[]}

def dense_centres(columns, rows, pitch):
    points = [(i*pitch+(j%2)*pitch/2, j*pitch*math.sqrt(3)/2) for j in range(rows) for i in range(columns)]
    cx = (min(x for x,y in points)+max(x for x,y in points))/2
    cy = (min(y for x,y in points)+max(y for x,y in points))/2
    return [(x-cx,y-cy) for x,y in points]

def cassette(p):
    common_guards(p)
    cols, rows = int(p["columns"]), int(p["rows"])
    require(cols >= 2 and rows >= 2 and cols*rows <= 60, "Cassette range is 2x2 through 60 pockets")
    pitch = float(p["pitch_mm"])
    require(pitch >= p["pocket_af_mm"]+p["mouth_af_growth_mm"]+1.3, "Nominal lattice clearance fails; mesh check also required")
    centres = dense_centres(cols,rows,pitch)
    mouth = p["pocket_af_mm"]+p["mouth_af_growth_mm"]
    width = max(x for x,y in centres)-min(x for x,y in centres)+mouth+2*p["edge_margin_mm"]
    depth = max(y for x,y in centres)-min(y for x,y in centres)+2*mouth/math.sqrt(3)+2*p["edge_margin_mm"]
    height = p["base_mm"]+p["pocket_depth_mm"]
    solid = polygon_prism(clipped_rectangle(width,depth,2.5),height)
    pockets=[]
    for c in centres:
        cutter, feature=hex_pocket(c,height,p)
        solid=solid.cut(cutter); pockets.append(feature)
    key_width, key_depth = float(p["key_width_mm"]), float(p["key_depth_mm"])
    require(key_width >= 5 and 1.3 <= key_depth <= p["edge_margin_mm"]-1.3, "Key jeopardises exterior ligament")
    key_x = width*.25
    solid=solid.cut(block(key_width,key_depth+1,height+2,key_x,depth/2+.5-key_depth/2,-1))
    gap=float(p["dock_clearance_per_side_mm"]); wall=float(p["dock_wall_mm"])
    require(.15 <= gap <= .8, "Use clearance coupon before leaving .15-.8 mm per-side range")
    require(wall >= 2.4, "Dock walls below structural starting point")
    dw, dd = width+2*(gap+wall), depth+2*(gap+wall)
    floor=float(p["dock_floor_mm"]); rail=float(p["dock_rail_height_mm"])
    require(floor >= 3 and rail >= 3, "Dock floor/rail too thin")
    dock=polygon_prism(clipped_rectangle(dw,dd,3),floor+rail)
    cavity=polygon_prism(clipped_rectangle(width+2*gap,depth+2*gap,2.3),rail+1,floor)
    dock=dock.cut(cavity)
    window=float(p["finger_window_mm"])
    require(16 <= window < width/2-3, "Finger window too small or removes keyed wall")
    dock=dock.cut(block(window,dd+2,rail+1,0,0,floor))
    # Keep the same mating front/side boundaries, but join the key into the
    # rear wall. Ending it short left a 0.35 mm exposed floor strip behind it.
    key_overlap=.30
    dock=dock.fuse(block(key_width-2*gap,key_depth+key_overlap,rail,key_x,
                         depth/2+gap-key_depth/2+key_overlap/2,floor))
    join_depth=float(p["join_depth_mm"]); join_root=float(p["join_root_mm"]); join_tip=float(p["join_tip_mm"])
    require(join_root>=5 and join_tip>=join_root+2, "Dovetail root/tip too small")
    male=[(dw/2-1,-join_root/2),(dw/2+join_depth,-join_tip/2),
          (dw/2+join_depth,join_tip/2),(dw/2-1,join_root/2)]
    dock=dock.fuse(polygon_prism(male,floor))
    flange=block(join_depth+wall+1,join_tip+2*wall,floor,-dw/2-(join_depth+wall-1)/2,0)
    dock=dock.fuse(flange)
    socket_centre=-dw/2-join_depth-wall
    slope=(join_tip-join_root)/(2*(join_depth+1))
    # True normal offsets avoid pinching the sloped mating faces at the tip.
    xs=(-2,join_depth+gap)
    half=[join_root/2+slope*(x+1)+gap*math.sqrt(1+slope*slope) for x in xs]
    socket=[(socket_centre+xs[0],-half[0]),(socket_centre+xs[1],-half[1]),
            (socket_centre+xs[1],half[1]),(socket_centre+xs[0],half[0])]
    dock=dock.cut(polygon_prism(socket,floor+2,-1))
    return [
        part("cassette",solid,"Keyed removable bit cassette",pockets,
             functional_capacity=cols*rows, section_z_mm=[0,height],
             effect_plate_orientation="Optional: rotate 180 degrees about X; test dense-face coupon first",
             pocket_rows=rows,pocket_columns=cols,
             critical_interfaces={"rear_key_width_mm":key_width,"rear_key_depth_mm":key_depth},
             support_assumption="Tapered through-exits; no trapped blind-pocket roof"),
        part("dock",dock,"Interlocking, finger-access cassette dock",
             assembly={"cassette_seating_z_mm":floor,"clearance_per_side_mm":gap,
                       "adjacent_dock_translation_mm":[dw+join_depth+wall,0,0]},
             minimum_structural_wall_mm=wall,minimum_base_mm=floor,
             support_assumption="Top-open nest and planar connectors; no internal supports intended")]

def splayed(p):
    common_guards(p)
    cols=int(p["columns"]); pitch=float(p["column_pitch_mm"])
    require(3<=cols<=8,"Access rail admits 3 to 8 columns")
    angles=list(p["row_angles_degrees"]); heights=list(p["row_heights_mm"])
    require(len(angles)==3 and len(heights)==3 and heights==sorted(heights),"Three ascending access tiers required")
    row_spacing=float(p["row_spacing_mm"]); tier_depth=float(p["tier_depth_mm"])
    require(tier_depth>=row_spacing and row_spacing>=18,"Tiers must meet and leave finger separation")
    width=(cols-1)*pitch+2*p["edge_margin_mm"]+p["pocket_af_mm"]+p["mouth_af_growth_mm"]
    # Derive the foot from the *shifted tier union*, not the unshifted row
    # centres. A centred fixed-depth foot left a 0.67 mm exposed front ledge.
    limits=[]
    for row,(angle,height) in enumerate(zip(angles,heights)):
        yc=(row-1)*row_spacing+(height-p["base_mm"])*math.tan(math.radians(angle))/2
        limits.append((yc-tier_depth/2,yc+tier_depth/2))
    ymin=min(y[0] for y in limits);ymax=max(y[1] for y in limits)
    margin=float(p["foot_margin_mm"]);clip=float(p["foot_corner_clip_mm"])
    require(margin>=2.4,"Foot margin below structural starting point")
    require(clip>=1.3 and 2*margin-clip>=1.3*math.sqrt(2)+.1,"Foot corner clips jeopardise exposed-face ligaments")
    solid=polygon_prism(clipped_rectangle(width+2*margin,ymax-ymin+2*margin,clip),p["base_mm"]).translate((0,(ymin+ymax)/2,0))
    pockets=[];cutters=[]
    for row,(angle,height) in enumerate(zip(angles,heights)):
        yc=(row-1)*row_spacing
        max_shift=(height-p["base_mm"])*math.tan(math.radians(angle))
        solid=solid.fuse(block(width,tier_depth,height,0,yc+max_shift/2))
        for i in range(cols):
            centre=((i-(cols-1)/2)*pitch,yc)
            cutter,feature=hex_pocket(centre,height,p,angle,(0,1))
            cutters.append(cutter);pockets.append(feature)
    # Finish every body union before cutting: subsequent tiers cannot refill bores.
    for cutter in cutters:solid=solid.cut(cutter)
    return [part("access-rail",solid,"Three-tier splayed access rail",pockets,
                 functional_capacity=cols*3,row_angles_degrees=angles,row_heights_mm=heights,
                 section_z_mm=[0,p["base_mm"],*heights],minimum_base_mm=p["base_mm"],
                 foot_margin_mm=margin,foot_corner_clip_mm=clip,
                 effect_plate_orientation="Base-down only for the stepped rail; use the flat dense coupon for plate trials",
                 handling="Front row leans forward; rear row backward. Longer bits belong at the rear. Lift along each axis.",
                 support_assumption="Stepped top, inclined open shafts, tapered exits; no hidden roof")]

def corner(p):
    common_guards(p)
    side=float(p["side_mm"]);h=p["base_mm"]+p["pocket_depth_mm"]
    require(side>=96,"Corner pocket/tray layout requires at least 96 mm")
    clip=float(p["corner_clip_mm"])
    outline=[(clip,0),(side-clip,0),(side-clip/math.sqrt(2),clip/math.sqrt(2)),
             (clip/math.sqrt(2),side-clip/math.sqrt(2)),(0,side-clip),(0,clip)]
    solid=polygon_prism(outline,h)
    pitch=float(p["pitch_mm"]);inset=float(p["row_inset_mm"])
    outer_count=int(p["outer_arm_count"]);inner_count=int(p["inner_arm_count"])
    require(outer_count>=4 and inner_count>=2,"Corner arms too short")
    centres=[]
    for i in range(outer_count):centres.append((inset+i*pitch,inset))
    for i in range(1,outer_count):centres.append((inset,inset+i*pitch))
    inner=inset+pitch
    for i in range(inner_count):centres.append((inner+i*pitch,inner))
    for i in range(1,inner_count):centres.append((inner,inner+i*pitch))
    pockets=[]
    for c in centres:
        cutter,feature=hex_pocket(c,h,p);solid=solid.cut(cutter);pockets.append(feature)
    lo=float(p["tray_inner_start_mm"]);edge=float(p["tray_diagonal_mm"])
    tray=[(lo,lo),(edge-lo,lo),(lo,edge-lo)]
    floor=float(p["tray_floor_mm"])
    require(floor>=3 and lo>inner+6,"Tray floor/arm clearance insufficient")
    require(edge>2*lo+12 and edge<side-4,"Fastener well too small or too near the front rim")
    well=polygon_prism(tray,h-floor+1,floor)
    c=float(p["tray_chamfer_mm"])
    toptray=[(lo-c,lo-c),(edge-lo+c*(1+math.sqrt(2)),lo-c),(lo-c,edge-lo+c*(1+math.sqrt(2)))]
    cham=loft_profiles([(h-c,tray),(h,toptray),(h+1,toptray)])
    solid=solid.cut(well.fuse(cham)).rotate((0,0,0),(0,0,1),180).translate((side/2,side/2,0))
    for f in pockets:f["centre_floor_xy_mm"]=[side/2-v for v in f["centre_floor_xy_mm"]]
    return [part("corner-dock",solid,"Corner service dock with fastener well",pockets,
                 functional_capacity=len(pockets),section_z_mm=[0,h],tray_floor_mm=floor,
                 tray_opening="Triangular well between perpendicular bit-storage arms",
                 minimum_base_mm=p["base_mm"],
                 effect_plate_orientation="Print base-down. Inverting creates a broad blind-well roof and is not admitted.",
                 handling="Pull bits along +Z. Reach the fastener well from the diagonal front.",
                 support_assumption="Open well and tapered bit exits; supports not intended")]

def round_cutter(x,y,top,diameter,floor,chamfer):
    bore=cq.Solid.makeCylinder(diameter/2,top-floor+1,cq.Vector(x,y,floor))
    cone=cq.Solid.makeCone(diameter/2,diameter/2+chamfer,chamfer,cq.Vector(x,y,top-chamfer))
    return bore.fuse(cone)

def drill_index(p):
    floor=float(p["base_mm"]);wall=float(p["minimum_wall_mm"])
    require(floor>=3.6 and wall>=2.4,"Drill index floor/walls below structural starting point")
    sizes=p["nominal_shanks_by_row_mm"];heights=p["row_heights_mm"]
    require(len(sizes)==len(heights)==3 and heights==sorted(heights),"Three ascending drill rows required")
    require(all(row and all(d>0 for d in row) for row in sizes),"Every drill row needs positive nominal diameters")
    cols=max(map(len,sizes));pitch=float(p["column_pitch_mm"]);row_pitch=float(p["row_pitch_mm"])
    require(p["diametral_clearance_mm"]>=.2,"Use a printed fit check before smaller diametral allowances")
    clip=float(p["exterior_corner_clip_mm"])
    require(1.6<=clip<=wall,"Drill exterior corner clips must preserve printable side-notch floors and rims")
    width=(cols-1)*pitch+max(max(a) for a in sizes)+2*wall+8
    depth=3*row_pitch+p["accessory_lane_width_mm"]+2*wall
    solid=polygon_prism(clipped_rectangle(width,depth,4),floor)
    features=[];cutters=[]
    front=-depth/2;lane=p["accessory_lane_width_mm"];laneh=float(p["accessory_lane_height_mm"])
    rim=polygon_prism(clipped_rectangle(width,lane+2*wall,clip),laneh).translate((0,front+(lane+2*wall)/2,0))
    rim=rim.cut(block(width-2*wall,lane,laneh+1,0,front+wall+lane/2,floor))
    solid=solid.fuse(rim)
    for r,(row,height) in enumerate(zip(sizes,heights)):
        y=front+2*wall+lane+(r+.5)*row_pitch
        solid=solid.fuse(polygon_prism(clipped_rectangle(width,row_pitch,clip),height).translate((0,y,0)))
        for i,nominal in enumerate(row):
            d=float(nominal)+p["diametral_clearance_mm"];x=(i-(len(row)-1)/2)*pitch
            cutters.append(round_cutter(x,y,height,d,floor,p["mouth_chamfer_mm"]))
            features.append({"kind":"round","centre_floor_xy_mm":[x,y],"floor_z_mm":floor,
                             "top_z_mm":height,"diameter_mm":d,"nominal_shank_mm":nominal,
                             "chamfer_height_mm":p["mouth_chamfer_mm"],"angle_degrees":0})
    for cutter in cutters:solid=solid.cut(cutter)
    return [part("drill-index",solid,"Stepped drill index with horizontal accessory trough",features,
                 section_z_mm=[0,laneh,*heights],minimum_structural_wall_mm=wall,minimum_base_mm=floor,
                 functional_capacity=len(features),drill_nominal_shanks_by_row_mm=sizes,
                 handling="Store blunt shanks downward. Cutting ends remain exposed; stationary rack, not a transport case.",
                 support_assumption="Vertical blind bores and an open trough; upright print only",
                 effect_plate_orientation="Base-down only; do not invert blind bores")]

def coupons(p):
    common_guards(p);parts=[]
    afs=list(p["test_af_mm"]);pitch=float(p["fit_pitch_mm"])
    height=p["base_mm"]+p["pocket_depth_mm"]
    width=(len(afs)-1)*pitch+16;depth=38
    solid=polygon_prism(clipped_rectangle(width,depth,3),height);pockets=[]
    for row,angle in enumerate((0,float(p["test_tilt_degrees"]))):
        y=-10 if row==0 else 8
        for i,af in enumerate(afs):
            c=((i-(len(afs)-1)/2)*pitch,y)
            cutter,feature=hex_pocket(c,height,p,angle,(0,1),af)
            solid=solid.cut(cutter);pockets.append(feature)
    parts.append(part("hex-fit-ladder",solid,"7.0 mm reference tolerance and tilt ladder",pockets,
                      section_z_mm=[0,height],coupon=True,test_af_mm=afs,
                      handling="AF increases left-to-right; front vertical, rear tilted. Centre column is 7.0 mm AF.",
                      support_assumption="Use real filament, nozzle and plate; record insertion and withdrawal"))
    centres=dense_centres(3,3,p["dense_pitch_mm"]);mouth=p["pocket_af_mm"]+p["mouth_af_growth_mm"]
    w=max(x for x,y in centres)-min(x for x,y in centres)+mouth+2*p["edge_margin_mm"]
    d=max(y for x,y in centres)-min(y for x,y in centres)+2*mouth/math.sqrt(3)+2*p["edge_margin_mm"]
    solid=polygon_prism(clipped_rectangle(w,d,2),height);pockets=[]
    for c in centres:
        cut,f=hex_pocket(c,height,p);solid=solid.cut(cut);pockets.append(f)
    parts.append(part("dense-ligament-coupon",solid,"Nine-pocket production-pitch ligament coupon",pockets,
                      section_z_mm=[0,height],coupon=True,
                      handling="Same pitch, AF, lead-in and floor transition as production cassette. Inspect narrow triple junctions.",
                      effect_plate_orientation="The separately exported face-down coupon is already oriented for an effect plate."))
    face_down=solid.rotate((0,0,0),(1,0,0),180).translate((0,0,height))
    parts.append(part("dense-ligament-coupon-face-down",face_down,"Effect-plate-oriented dense ligament coupon",pockets,
                      section_z_mm=[0,height],coupon=True,
                      print_orientation="As exported: broad bit-opening face at Z=0, 4.2 mm exits upward",
                      inspection_transform={"rotate_x_degrees":180,"translate_z_mm":height},
                      handling="Geometry-identical to upright dense coupon. Examine actual first-layer paths and effect-plate finish."))
    keyw=float(p["key_width_mm"]);keyd=float(p["key_depth_mm"]);keyh=6
    male=block(20,16,3).fuse(block(keyw,keyd,keyh,0,0,3))
    parts.append(part("key-fit-male",male,"Keyed cassette fit coupon male",coupon=True,
                      handling="Alignment-only 2 mm key; no retention or load rating."))
    clearances=list(p["key_clearances_per_side_mm"]);receiver=block(len(clearances)*22,20,8)
    for i,gap in enumerate(clearances):
        x=(i-(len(clearances)-1)/2)*22
        receiver=receiver.cut(block(keyw+2*gap,keyd+2*gap,7,x,0,2))
    parts.append(part("key-fit-receiver",receiver,"Keyed cassette clearance ladder",coupon=True,
                      clearances_per_side_mm=clearances,minimum_base_mm=2,
                      handling="Clearance increases left-to-right. Centre socket matches 0.35 mm per-side production fit."))
    nominal=list(p["test_drill_nominal_mm"]);gaps=list(p["test_drill_clearances_mm"])
    dpitch=18.0;rpitch=15.0;dh=10.0;dfloor=float(p["base_mm"]);dc=.6
    drill=polygon_prism(clipped_rectangle((len(nominal)-1)*dpitch+18,(len(gaps)-1)*rpitch+18,3),dh)
    drills=[]
    for r,gap in enumerate(gaps):
        y=(r-(len(gaps)-1)/2)*rpitch
        for i,n in enumerate(nominal):
            x=(i-(len(nominal)-1)/2)*dpitch;diameter=n+gap
            drill=drill.cut(round_cutter(x,y,dh,diameter,dfloor,dc))
            drills.append({"kind":"round","centre_floor_xy_mm":[x,y],"floor_z_mm":dfloor,
                           "top_z_mm":dh,"diameter_mm":diameter,"nominal_shank_mm":n,
                           "chamfer_height_mm":dc,"angle_degrees":0})
    parts.append(part("drill-fit-ladder",drill,"Round-shank diametral-clearance ladder",drills,
                      coupon=True,section_z_mm=[0,dh],nominal_shanks_mm=nominal,
                      diametral_clearances_front_to_rear_mm=gaps,
                      handling="Nominal sizes increase left-to-right. Front/middle/rear rows add 0.4/0.6/0.8 mm to the nominal diameter."))
    return parts

def build(variant: str, params: dict):
    require(variant in VARIANTS,f"Unknown variant: {variant}")
    return {"keyed-bit-cassette":cassette,"splayed-access-rail":splayed,
            "corner-service-dock":corner,"drill-index":drill_index,"fit-coupons":coupons}[variant](params)

def load_params(variant):
    return json.loads((Path(__file__).parent/variant/"params.json").read_text())

def validate_exports(variant,params,directory):
    import importlib.util
    path=Path(__file__).with_name("validate.py")
    spec=importlib.util.spec_from_file_location("workshop_tool_docks_validator",path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module.analyse(variant,params,directory)

if __name__=="__main__":
    raise SystemExit("Use the common command from the repository root: python tools/fabrication.py generate --family workshop-tool-docks")
