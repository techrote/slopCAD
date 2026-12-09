"""Tool Access Systems: parametric stationary storage, mm, +Y rear, +Z up.
Tool defaults are declared envelopes, not manufacturer dimensions.
"""
from __future__ import annotations
import math
import cadquery as cq
from shapely.geometry import Polygon, box as polygon_box
VARIANTS=["socket-post-cassette","open-throat-plier-rack","side-entry-l-key-dock","rotary-cutter-vault","fit-coupons"]
PRODUCT_VARIANTS=VARIANTS[:4]
IDENTITY={"translate_mm":[0,0,0],"rotate_xyz_deg":[0,0,0]}

def require(ok,message):
    if not ok: raise ValueError(message)

def block(w,d,h,x=0,y=0,z=0):
    require(min(w,d,h)>0,"Nonpositive block dimension")
    return cq.Workplane("XY").box(w,d,h,centered=(True,True,False)).translate((x,y,z)).val()

def prism(points,height,z=0):
    return cq.Workplane("XY").polyline(points).close().extrude(height).translate((0,0,z)).val()

def prism_y(points,y0,y1):
    wire=cq.Wire.makePolygon([cq.Vector(x,y0,z) for x,z in points],close=True)
    return cq.Solid.extrudeLinear(wire,[],cq.Vector(0,y1-y0,0))

def prism_x(points,x0,x1):
    wire=cq.Wire.makePolygon([cq.Vector(x0,y,z) for y,z in points],close=True)
    return cq.Solid.extrudeLinear(wire,[],cq.Vector(x1-x0,0,0))

def clipped(w,d,c=3,key_clip=None):
    x,y=w/2,d/2;k=c if key_clip is None else key_clip
    require(min(w,d)>2*max(c,k),"Corner clips consume footprint")
    return [(-x+c,-y),(x-c,-y),(x,-y+c),(x,y-k),(x-k,y),(-x+c,y),(-x,y-c),(-x,-y+c)]

def offset_polygon(points,gap):
    p=Polygon(points).buffer(gap,join_style=2)
    require(p.geom_type=="Polygon" and p.is_valid,"Invalid offset footprint")
    return list(p.exterior.coords)[:-1]

def cylinder(diameter,height,x=0,y=0,z=0):
    return cq.Solid.makeCylinder(diameter/2,height,cq.Vector(x,y,z))

def square_post(x,y,floor,height,af,chamfer):
    require(0<chamfer<min(af/3,height/3),"Storage post lead-in consumes post")
    profiles=[]
    for z,size in ((floor,af),(floor+height-chamfer,af),(floor+height,af-2*chamfer)):
        profiles.append(cq.Wire.makePolygon([cq.Vector(x+dx*size/2,y+dy*size/2,z)
                        for dx,dy in ((-1,-1),(1,-1),(1,1),(-1,1))],close=True))
    return cq.Solid.makeLoft(profiles,ruled=True)

def part(name,shape,title,poses=None,features=None,**metadata):
    return {"name":name,"shape":shape.clean(),"metadata":{
        "title":title,"units":"mm","quantity":1,"print_orientation":"As exported, flat support face at Z=0",
        "assembly_poses":poses if poses is not None else [IDENTITY],
        "material_starting_point":"PLA or PETG; dry stationary workshop storage",
        "physical_status":"UNPRINTED / Experimental / Draft / HOLD",
        "design_load_assumption":"Stationary storage; no carrying, drive torque, impact or strength rating",
        "minimum_exposed_feature_mm":1.3,**metadata},"features":features or []}

def socket_cassette(p):
    tools=p["sockets"];cols=int(p["columns"])
    require(cols>=2 and len(tools)==2*cols,"Socket cassette requires two equal rows")
    pitch,rows=p["column_pitch_mm"],p["row_pitch_mm"];clearance=p["post_total_clearance_mm"]
    require(.2<=clearance<=.8,"Storage post total clearance must be 0.2–0.8 mm")
    require(p["plate_mm"]>=3.6 and p["nest_floor_mm"]>=3.2 and p["nest_wall_mm"]>=3.2,"Socket support floor/walls below structural minimum")
    require(.25<=p["nest_clearance_per_side_mm"]<=.8,"Nest clearance outside coupon range")
    max_d=max(t["outer_diameter_mm"] for t in tools)
    w=(cols-1)*pitch+max_d+2*p["edge_margin_mm"];d=rows+max_d+2*p["edge_margin_mm"]
    require(max(w,d)<235,"Socket cassette footprint exceeds admitted bed envelope")
    outline=clipped(w,d,p["corner_clip_mm"],p["key_corner_clip_mm"])
    base=prism(outline,p["plate_mm"]);features=[]
    for i,t in enumerate(tools):
        x=(i%cols-(cols-1)/2)*pitch;y=(i//cols-.5)*rows
        af=t["drive_hole_af_mm"]-clearance;boss_d=t["outer_diameter_mm"]-p["bearing_edge_recess_mm"]
        require(af>=4.5,"Storage post too slender for this family")
        require(boss_d/2-af/math.sqrt(2)>=2.4,"Socket bearing rim below 2.4 mm")
        require(t["post_height_mm"]<=t["drive_depth_mm"]-1,"Post bottoms in assumed socket drive")
        require(t["socket_height_mm"]>=t["drive_depth_mm"]+2,"Socket envelope must extend above its drive recess")
        seat=p["plate_mm"]+p["bearing_height_mm"]
        base=base.fuse(cylinder(boss_d,p["bearing_height_mm"],x,y,p["plate_mm"]))
        base=base.fuse(square_post(x,y,seat,t["post_height_mm"],af,p["post_chamfer_mm"]))
        features.append({"kind":"socket_post","index":i,"centre_xy_mm":[x,y],"post_af_mm":af,
            "shaft_floor_z_mm":seat,"post_height_mm":t["post_height_mm"],"chamfer_mm":p["post_chamfer_mm"],
            "bearing_diameter_mm":boss_d,**t})
    for i,a in enumerate(features):
        for b in features[i+1:]:
            gap=math.dist(a["centre_xy_mm"],b["centre_xy_mm"])-(a["outer_diameter_mm"]+b["outer_diameter_mm"])/2
            require(gap>=p["minimum_socket_gap_mm"],"Socket outer envelopes overlap or lack handling gap")
    gap,wall,floor=p["nest_clearance_per_side_mm"],p["nest_wall_mm"],p["nest_floor_mm"]
    cavity=offset_polygon(outline,gap);outer=offset_polygon(outline,gap+wall)
    nh=floor+p["nest_rail_height_mm"]
    nest=prism(outer,nh).cut(prism(cavity,nh,floor))
    for sign in (-1,1):
        nest=nest.cut(block(2*(wall+gap+2),p["finger_window_mm"],nh,sign*(w/2+gap+wall/2),0,floor))
    return [part("socket-cassette",base,"Key-corner socket post cassette",
        poses=[{"translate_mm":[0,0,floor],"rotate_xyz_deg":[0,0,0]}],features=features,
        fixture_kind="socket_cassette",capacity=len(tools),critical_z_mm=[0,p["plate_mm"],seat,*[seat+t["post_height_mm"] for t in tools]],
        support_outline_xy_mm=outline,assumed_tool_envelopes=features,
        handling="Lift by exposed plate edges only when empty. Posts locate sockets; they are not drive adapters."),
        part("socket-nest",nest,"Key-corner cassette landing nest",fixture_kind="socket_nest",
        critical_z_mm=[0,floor,nh],cassette_seating_z_mm=floor,clearance_per_side_mm=gap,nominal_wall_mm=wall,
        handling="Enlarged corner selects orientation. Empty cassette lifts vertically through side windows.")]

def plier_rack(p):
    tools=p["pliers"];pitch=p["lane_pitch_mm"]
    require(len(tools)>=2,"Plier rack needs at least two independently measured lanes")
    require(p["floor_mm"]>=3.6 and p["frame_rail_mm"]>=5,"Plier frame below structural minimum")
    require(p["body_y_mm"]+p["body_land_depth_mm"]<p["handle_y_mm"]-10,"Body and handle supports must leave a lifting opening")
    half=max(t["closed_handle_width_mm"] for t in tools)/2+p["side_margin_mm"];w=(len(tools)-1)*pitch+2*half
    ymin=min(p["body_y_mm"]-t["head_length_mm"] for t in tools)-p["tip_end_clearance_mm"]
    ymax=max(p["body_y_mm"]+t["overall_length_mm"]-t["head_length_mm"] for t in tools)+p["rear_end_clearance_mm"]
    length=ymax-ymin;floor=p["floor_mm"]
    require(max(w,length)<=238,"Plier rack footprint exceeds admitted bed envelope")
    solid=prism(clipped(w,length,p["corner_clip_mm"]),floor).translate((0,(ymin+ymax)/2,0))
    solid=solid.fuse(block(w-2*p["corner_clip_mm"],p["guard_wall_mm"],p["tip_guard_z_mm"]-floor,0,ymin+p["guard_wall_mm"]/2,floor))
    solid=solid.fuse(block(w-2*p["corner_clip_mm"],p["guard_wall_mm"],p["rear_guard_z_mm"]-floor,0,ymax-p["guard_wall_mm"]/2,floor))
    features=[];front=p["body_y_mm"]-p["body_land_depth_mm"]/2
    for i,t in enumerate(tools):
        x=(i-(len(tools)-1)/2)*pitch;throat=t["neck_width_mm"]+p["throat_total_clearance_mm"]
        outside=t["body_bearing_width_mm"]+2*p["bearing_edge_mm"]
        require(t["body_bearing_width_mm"]-throat>=2*p["minimum_body_bearing_mm"],"Plier throat consumes body bearing pads")
        require(t["tip_width_mm"]+2*p["tip_side_clearance_mm"]<=throat,"Plier head cannot pass the open throat")
        require(t["body_support_z_mm"]-t["underbody_drop_mm"]>=floor+p["minimum_tip_floor_gap_mm"],"Plier tips would touch the protected floor")
        require(max(outside,t["closed_handle_width_mm"])+p["minimum_lane_gap_mm"]<=pitch,"Plier envelopes consume neighbouring lane access")
        require(min(t["body_support_z_mm"],t["handle_support_z_mm"])>=floor+8,"Plier supports too low for useful lift access")
        land=block(outside,p["body_land_depth_mm"],t["body_support_z_mm"]-floor,x,p["body_y_mm"],floor)
        land=land.cut(block(throat,p["body_land_depth_mm"],t["body_support_z_mm"]+2,x,front-p["body_rear_bridge_mm"]+p["body_land_depth_mm"]/2,floor))
        solid=solid.fuse(land)
        pw=t["handle_diameter_mm"]+p["handle_total_clearance_mm"]+2*p["handle_pad_edge_mm"]
        for sign in (-1,1):
            hx=x+sign*t["handle_center_spacing_mm"]/2
            solid=solid.fuse(block(pw,p["handle_pad_depth_mm"],t["handle_support_z_mm"]-floor,hx,p["handle_y_mm"],floor))
            solid=solid.fuse(block(p["handle_cheek_mm"],p["handle_pad_depth_mm"],p["handle_cheek_height_mm"],
                hx+sign*(pw-p["handle_cheek_mm"])/2,p["handle_y_mm"],t["handle_support_z_mm"]))
        start=p["body_y_mm"]+p["body_land_depth_mm"]/2+p["frame_rail_mm"]
        end=p["handle_y_mm"]-p["handle_pad_depth_mm"]/2-p["frame_rail_mm"]
        require(end-start>=28,"Plier lifting window too short")
        ww=min(p["finger_window_width_mm"],pitch-2*p["frame_rail_mm"])
        solid=solid.cut(prism(clipped(ww,end-start,3),floor+2,-1).translate((x,(start+end)/2,0)))
        features.append({"kind":"plier_lane","index":i,"centre_x_mm":x,"body_y_mm":p["body_y_mm"],"handle_y_mm":p["handle_y_mm"],
            "throat_width_mm":throat,"body_front_y_mm":front,"body_land_depth_mm":p["body_land_depth_mm"],
            "body_rear_bridge_mm":p["body_rear_bridge_mm"],"finger_window_xy_bounds_mm":[x-ww/2,start,x+ww/2,end],**t})
    return [part("plier-rack",solid,"Open-throat body-and-handle plier rack",features=features,fixture_kind="plier_rack",
        critical_z_mm=[0,floor,p["tip_guard_z_mm"],p["rear_guard_z_mm"],*[t["body_support_z_mm"] for t in tools],
        *[t["handle_support_z_mm"]+p["handle_cheek_height_mm"] for t in tools]],
        assumed_tool_envelopes=features,floor_mm=floor,nominal_frame_rail_mm=p["frame_rail_mm"],
        handling="Store closed pliers horizontally on measured hinge shoulders and handles; lift through middle windows. Guarded front bay protects pointed jaws.")]

def l_key_dock(p,coupon=False):
    keys=p["keys"];pitch=p["pitch_mm"];floor=p["floor_mm"];roof=p["comb_top_mm"]
    require(len(keys)>=2,"L-key comb requires at least two sizes")
    require(floor>=3.6 and p["wall_mm"]>=3.2,"L-key floor/walls below structural minimum")
    require(.4<=p["slot_total_clearance_mm"]<=1.2,"L-key throat clearance outside coupon range")
    maxd=max(k["across_corners_envelope_mm"] for k in keys)
    require(pitch-maxd-p["slot_total_clearance_mm"]-p["entry_flare_mm"]>=3.2,"L-key comb fingers too narrow")
    depth=max(k["short_leg_mm"] for k in keys)+p["rear_margin_mm"]-p["front_y_mm"]
    width=(len(keys)-1)*pitch+maxd+2*p["edge_margin_mm"]
    require(max(width,depth)<235,"L-key footprint exceeds admitted bed envelope")
    yc=(p["front_y_mm"]+max(k["short_leg_mm"] for k in keys)+p["rear_margin_mm"])/2
    solid=prism(clipped(width,depth,p["corner_clip_mm"]),floor).translate((0,yc,0))
    back=p["spine_front_y_mm"];front=p["comb_front_y_mm"];uf=p["comb_underside_front_mm"];ub=uf-(back-front)
    require(ub>=floor+maxd+2,"L-key rear tunnel roof would cut short-leg clearance")
    require(roof-uf>=3.2,"L-key comb front wall below 3.2 mm")
    solid=solid.fuse(block(width,p["wall_mm"]+4,roof-floor,0,back+(p["wall_mm"]+4)/2,floor))
    solid=solid.fuse(prism_x([(front,uf),(back,ub),(back,roof),(front,roof)],-width/2,width/2))
    features=[]
    for i,k in enumerate(keys):
        x=(i-(len(keys)-1)/2)*pitch;dia=k["across_corners_envelope_mm"];gap=dia+p["slot_total_clearance_mm"]
        require(dia>=k["af_mm"]*2/math.sqrt(3)-.02,"L-key envelope is smaller than ideal hex corners")
        require(k["outer_bend_radius_mm"]>=dia/2 and k["long_leg_mm"]>roof+10,"L-key bend/long-leg envelope is inconsistent")
        cut=block(gap,-front+2,roof+2,x,(front-2)/2,floor).fuse(cylinder(gap,roof+2,x,0,floor))
        flare=p["entry_flare_mm"]
        mouth=[(x-gap/2-flare/2,front-1),(x+gap/2+flare/2,front-1),(x+gap/2,-1),(x-gap/2,-1)]
        cut=cut.fuse(prism(mouth,roof+2,floor))
        spring=floor+dia+p["short_leg_roof_clearance_mm"];a=gap/2
        profile=[(x-a,floor),(x+a,floor),(x+a,spring),(x,spring+a),(x-a,spring)]
        cut=cut.fuse(prism_y(profile,-.1,k["short_leg_mm"]+p["rear_margin_mm"]+1))
        bend=k["outer_bend_radius_mm"]+p["bend_clearance_mm"];bs=floor+bend+dia/2
        bend_peak=bs+a
        require(bend<back-.4,"L-key bend clearance enters rear spine")
        require(uf-(bend-front)-bend_peak>=2.4,"L-key bend roof intersects cantilever transition")
        profile=[(x-a,floor),(x+a,floor),(x+a,bs),(x,bs+a),(x-a,bs)]
        cut=cut.fuse(prism_y(profile,-1,bend))
        solid=solid.cut(cut)
        features.append({"kind":"l_key","index":i,"centre_x_mm":x,"slot_width_mm":gap,"floor_mm":floor,
            "comb_top_mm":roof,"comb_front_y_mm":front,"spine_front_y_mm":back,
            "short_leg_roof_clearance_mm":p["short_leg_roof_clearance_mm"],
            "bend_clearance_roof_peak_z_mm":bend_peak,"bend_clearance_end_y_mm":bend,
            "comb_underside_front_mm":uf,**k})
    return [part("l-key-entry-coupon" if coupon else "l-key-dock",solid,
        "L-key open-entry comb section" if coupon else "Side-entry upright L-key dock",features=features,
        fixture_kind="l_key_dock",coupon=coupon,
        critical_z_mm=[0,floor,ub,uf,roof,*[f["bend_clearance_roof_peak_z_mm"] for f in features]],
        assumed_tool_envelopes=features,
        handling="Short legs point rearward on the base; long legs point up. Slide forward out of the comb, then lift. Measure ball ends, coatings and bend envelopes.")]

def runner_profile(p,centre=0):
    a,b=p["rail_stem_mm"]/2,p["rail_head_mm"]/2;t=p["lid_mm"];h=t+p["rail_stem_height_mm"];end=h+p["rail_taper_height_mm"]
    require(b>a and (b-a)/p["rail_taper_height_mm"]<=1,"Cover runner overhang exceeds 45 degrees")
    return [(centre-a,t-.2),(centre+a,t-.2),(centre+a,h),(centre+b,end),(centre-b,end),(centre-a,h)]

def groove_profile(p,centre,pose_z,bearing_z,clearance):
    male=Polygon([(x,pose_z-z) for x,z in runner_profile(p,centre)])
    expanded=male.buffer(clearance,join_style=2)
    cut=expanded.intersection(polygon_box(centre-100,bearing_z,centre+100,pose_z+10))
    top=max(z for x,z in cut.exterior.coords)
    merged=cut.union(polygon_box(centre-p["rail_stem_mm"]/2-clearance,top-.1,centre+p["rail_stem_mm"]/2+clearance,pose_z+10))
    require(merged.geom_type=="Polygon","Disconnected cover groove cutter")
    return list(merged.exterior.coords)[:-1]

def vault(p):
    tools=p["cutters"];pitch=p["pitch_mm"]
    require(len(tools)>=3,"Cutter vault requires at least three tool envelopes")
    require(p["floor_mm"]>=3.6 and p["lid_mm"]>=2.8,"Vault floor/cover below structural minimum")
    require(.25<=p["track_clearance_mm"]<=.65,"Vault track clearance outside coupon range")
    require(p["rail_wall_mm"]>=p["rail_head_mm"]+2*p["track_clearance_mm"]+4.8,"Vault groove leaves insufficient side wall")
    maxhead=max(t["head_diameter_mm"] for t in tools);inside=(len(tools)-1)*pitch+maxhead+2*p["head_side_margin_mm"]
    width=inside+2*p["rail_wall_mm"];length=p["case_length_mm"]
    require(max(width,length+p["pull_tab_mm"])<=238,"Cutter vault footprint exceeds admitted bed envelope")
    axis=p["floor_mm"]+maxhead/2+p["head_floor_clearance_mm"]
    roof=axis+maxhead/2+p["head_roof_clearance_mm"];pose=roof+p["lid_mm"]
    rend=p["lid_mm"]+p["rail_stem_height_mm"]+p["rail_taper_height_mm"];bearing=pose-rend
    walltop=roof-p["track_clearance_mm"]
    require(bearing>=p["floor_mm"]+3,"Cover track too low for the cavity")
    xs=[(i-(len(tools)-1)/2)*pitch for i in range(len(tools))]
    for i,t in enumerate(tools):
        require(t["head_diameter_mm"]>=t["shank_diameter_mm"],"Cutter head envelope smaller than shank")
        require(p["support_side_mm"]-.5-t["shank_diameter_mm"]*(math.sqrt(2)-1)/2>=2.4,
            "Cutter V-rest top lands below 2.4 mm")
        if i:require(pitch-(t["head_diameter_mm"]+tools[i-1]["head_diameter_mm"])/2>=p["minimum_head_gap_mm"],"Cutter heads overlap or lose access gap")
        rear=p["tail_y_mm"]-(t["overall_length_mm"]-t["head_length_mm"])
        require(rear+p["head_shank_gap_mm"]<=min(p["support_y_mm"])-p["support_depth_mm"]/2,"Cutter head intersects front shank support")
        require(p["tail_y_mm"]<=length/2-p["end_wall_mm"]-3,"Cutter tail touches vault end wall")
        require(p["tail_y_mm"]-t["overall_length_mm"]>=-length/2+p["end_wall_mm"]+3,"Cutter head touches front end wall")
    base=prism(clipped(width,length,p["corner_clip_mm"]),p["floor_mm"])
    rails=[-(inside+p["rail_wall_mm"])/2,(inside+p["rail_wall_mm"])/2]
    stop=length/2-p["track_stop_mm"];rail_len=2*stop
    for x in rails:
        wall=block(p["rail_wall_mm"],length,walltop-p["floor_mm"],x,0,p["floor_mm"])
        wall=wall.cut(prism_y(groove_profile(p,x,pose,bearing,p["track_clearance_mm"]),-length/2-1,stop))
        base=base.fuse(wall)
    for sign in (-1,1):
        base=base.fuse(block(inside,p["end_wall_mm"],walltop-p["floor_mm"],0,sign*(length-p["end_wall_mm"])/2,p["floor_mm"]))
    features=[]
    for i,(x,t) in enumerate(zip(xs,tools)):
        r=t["shank_diameter_mm"]/2;apex=axis-r*math.sqrt(2);top=axis+.5;pw=t["shank_diameter_mm"]+2*p["support_side_mm"]
        for y in p["support_y_mm"]:
            pad=block(pw,p["support_depth_mm"],top-p["floor_mm"],x,y,p["floor_mm"])
            cut=prism_y([(x-(top-apex)-1,top+1),(x,apex),(x+(top-apex)+1,top+1)],y-p["support_depth_mm"],y+p["support_depth_mm"])
            base=base.fuse(pad.cut(cut))
        features.append({"kind":"cutter","index":i,"centre_x_mm":x,"axis_z_mm":axis,"v_apex_z_mm":apex,
            "support_y_mm":p["support_y_mm"],"tail_y_mm":p["tail_y_mm"],**t})
    lid=prism(clipped(width,length,p["corner_clip_mm"]),p["lid_mm"])
    lid=lid.fuse(block(p["pull_tab_width_mm"],p["pull_tab_mm"]+2,p["lid_mm"],0,length/2+p["pull_tab_mm"]/2-1))
    hole=p["pull_tab_mm"]-2*p["pull_tab_rim_mm"]
    require(hole>=3 and p["pull_tab_rim_mm"]>=2.4,"Pull-tab opening leaves narrow rim")
    lid=lid.cut(block(p["pull_tab_width_mm"]-2*p["pull_tab_rim_mm"],hole,p["lid_mm"]+2,0,length/2+p["pull_tab_mm"]/2-1,-1))
    for x in rails:lid=lid.fuse(prism_y(runner_profile(p,x),-rail_len/2,rail_len/2))
    # Clip the full wall assembly to the bed footprint: rectangular wall corners
    # must not start over the clipped-away floor corners at Z=floor.
    base=base.intersect(prism(clipped(width,length,p["corner_clip_mm"]),walltop+1))
    common={"axis_z_mm":axis,"roof_underside_z_mm":roof,"cover_pose_z_mm":pose,"track_bearing_z_mm":bearing,
        "rail_centres_x_mm":rails,"track_clearance_mm":p["track_clearance_mm"],"cover_travel_to_clear_mm":length+2,
        "track_end_stop_y_mm":stop,"runner_length_mm":rail_len}
    return [part("cutter-vault",base,"Protected rotary-cutter V-rest vault",features=features,fixture_kind="cutter_vault",
        critical_z_mm=[0,p["floor_mm"],*[f["v_apex_z_mm"] for f in features],axis+.5,bearing,walltop],
        assumed_tool_envelopes=features,nominal_wall_mm=p["rail_wall_mm"],floor_mm=p["floor_mm"],**common),
        part("sliding-cover",lid,"Captured dovetail sliding cover",poses=[{"translate_mm":[0,0,pose],"rotate_xyz_deg":[180,0,0]}],
        fixture_kind="vault_cover",critical_z_mm=[0,p["lid_mm"],p["lid_mm"]+p["rail_stem_height_mm"],rend],
        print_orientation="As exported: broad outer roof face on the bed, guide runners upward",
        handling="Slide towards -Y. Guide feet bear on actual track floors; this is not a transport latch.",**common)]

def fit_coupons(p):
    q=p["post_fit"];pitch=q["pitch_mm"];plate=block(5*pitch+20,24,4);features=[]
    for i,(af,c) in enumerate((a,c) for a in q["assumed_drive_af_mm"] for c in q["total_clearances_mm"]):
        x=(i-2.5)*pitch;size=af-c;plate=plate.fuse(square_post(x,0,4,q["height_mm"],size,q["chamfer_mm"]))
        features.append({"kind":"square_fit_post","centre_xy_mm":[x,0],"post_af_mm":size,"shaft_floor_z_mm":4,
            "post_height_mm":q["height_mm"],"chamfer_mm":q["chamfer_mm"],"assumed_drive_hole_af_mm":af,"total_clearance_mm":c})
    pieces=[part("socket-drive-fit-ladder",plate,"Square-drive storage-post fit ladder",features=features,coupon=True,
        fixture_kind="post_fit_coupon",critical_z_mm=[0,4,4+q["height_mm"]],
        poses=[{"translate_mm":[0,-65,0],"rotate_xyz_deg":[0,0,0]}])]
    pieces.extend(l_key_dock(p["l_key_section"],coupon=True))
    pieces[-1]["metadata"]["assembly_poses"]=[{"translate_mm":[-70,30,0],"rotate_xyz_deg":[0,0,0]}]
    q=p["plier_section"];body=block(q["outside_mm"],q["depth_mm"],q["floor_mm"])
    top=block(q["outside_mm"],q["depth_mm"],q["height_mm"]-q["floor_mm"],z=q["floor_mm"])
    top=top.cut(block(q["throat_mm"],q["depth_mm"],q["height_mm"]+1,0,-q["rear_bridge_mm"],q["floor_mm"]))
    pieces.append(part("plier-yoke-section",body.fuse(top),"Open-throat hinge-bearing coupon",coupon=True,
        fixture_kind="plier_yoke_coupon",throat_mm=q["throat_mm"],critical_z_mm=[0,q["floor_mm"],q["height_mm"]],
        poses=[{"translate_mm":[20,55,0],"rotate_xyz_deg":[0,0,0]}]))
    q=p["track_section"];end=q["lid_mm"]+q["rail_stem_height_mm"]+q["rail_taper_height_mm"]
    bearing=q["floor_mm"];pose=bearing+end;top=pose-q["lid_mm"]-max(q["clearances_mm"])
    base=block(3*q["pitch_mm"],q["length_mm"],bearing);centres=[(i-1)*q["pitch_mm"] for i in range(3)]
    for x,gap in zip(centres,q["clearances_mm"]):
        b=block(q["wall_block_mm"],q["length_mm"],top-bearing,x,0,bearing)
        b=b.cut(prism_y(groove_profile(q,x,pose,bearing,gap),-q["length_mm"]/2-1,q["length_mm"]/2-2))
        base=base.fuse(b)
    length=q["length_mm"]-4;lid=block(q["slider_width_mm"],length,q["lid_mm"]).fuse(prism_y(runner_profile(q),-length/2,length/2))
    pieces.extend([part("track-fit-receiver",base,"Three-clearance sliding-track coupon",coupon=True,fixture_kind="track_receiver_coupon",
        track_bearing_z_mm=bearing,cover_pose_z_mm=pose,rail_centres_x_mm=centres,clearances_mm=q["clearances_mm"],
        critical_z_mm=[0,bearing,top]),
        part("track-fit-slider",lid,"Sliding-track coupon runner",coupon=True,fixture_kind="track_slider_coupon",
        track_bearing_z_mm=bearing,cover_pose_z_mm=pose,critical_z_mm=[0,q["lid_mm"],q["lid_mm"]+q["rail_stem_height_mm"],end],
        poses=[{"translate_mm":[0,0,pose],"rotate_xyz_deg":[180,0,0]}])])
    return pieces

def build(variant,params):
    require(variant in VARIANTS,f"Unknown tool-access variant: {variant}")
    return {"socket-post-cassette":socket_cassette,"open-throat-plier-rack":plier_rack,
        "side-entry-l-key-dock":l_key_dock,"rotary-cutter-vault":vault,"fit-coupons":fit_coupons}[variant](params)

def validate_exports(variant,params,directory):
    from pathlib import Path
    import importlib.util
    spec=importlib.util.spec_from_file_location("tool_access_export_checks",Path(__file__).with_name("validate.py"))
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module.analyse(variant,params,Path(directory))
