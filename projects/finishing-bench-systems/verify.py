"""Independent final-mesh/STEP measurements for Finishing Bench Systems.

Section utility implementation adapted from the preserved Collection II verifier.

Topology, kernel validity and triangle self-intersection are separate common
gates. These checks measure final functional sections, pose actual exports,
require real gravity stops, and test lifted negatives. Finite probes do not
certify every possible parameter setting, printed fit, flow or strength.
"""
from __future__ import annotations
import hashlib
import html
import itertools
import json
import math
from pathlib import Path
import cadquery as cq
import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, MultiPoint, box as planar_box
from shapely.ops import unary_union
from fablib import require,load_mesh,planar_surface
from fab2lib import pose_shape,pose_matrix,bearing_witness,insertion_witness,horizontal_faces


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def section(mesh,coordinate,axis=2):
    normal=np.zeros(3);normal[axis]=1;origin=np.zeros(3);origin[axis]=coordinate
    path=mesh.section(plane_normal=normal,plane_origin=origin)
    require(path is not None,f"No mesh section on axis {axis} at {coordinate}")
    uv=[i for i in range(3) if i!=axis]
    rings=[Polygon(np.asarray(loop)[:,uv]) for loop in path.discrete if len(loop)>=4]
    require(rings and all(p.is_valid and p.area>1e-8 for p in rings),"Invalid mesh section loops")
    rings.sort(key=lambda p:p.area,reverse=True);parents=[]
    for i,ring in enumerate(rings):
        containers=[j for j,outer in enumerate(rings[:i]) if outer.contains(ring.representative_point())]
        parents.append(min(containers,key=lambda j:rings[j].area) if containers else None)
    def depth(i):
        n=0
        while parents[i] is not None:n+=1;i=parents[i]
        return n
    values=[]
    for i,p in enumerate(rings):
        if depth(i)%2==0:
            q=Polygon(p.exterior,[h.exterior.coords for j,h in enumerate(rings) if parents[j]==i])
            require(q.is_valid,"Invalid filled section polygon");values.append(q)
    return values


def holes(polygons):
    return [Polygon(r) for p in polygons for r in p.interiors]


def intervals(mesh,z,axis,fixed):
    shape=unary_union(section(mesh,z));b=mesh.bounds
    points=[(b[0,0]-2,fixed),(b[1,0]+2,fixed)] if axis==0 else [(fixed,b[0,1]-2),(fixed,b[1,1]+2)]
    value=shape.intersection(LineString(points))
    parts=list(value.geoms) if hasattr(value,"geoms") else [value];rows=[]
    for item in parts:
        if item.geom_type=="LineString" and item.length>1e-5:
            coords=np.asarray(item.coords)[:,axis];rows.append([float(coords.min()),float(coords.max())])
    require(rows,"Measured section line misses all material")
    return sorted(rows)


def ray_column(mesh,xy):
    origin=np.array([[xy[0],xy[1],mesh.bounds[1,2]+2]])
    locations,_,_=mesh.ray.intersects_location(origin,np.array([[0.,0.,-1.]]),multiple_hits=True)
    zs=sorted(set(round(float(p[2]),6) for p in locations))
    require(len(zs)==2 and abs(zs[0])<.002,f"Expected one solid floor column at {xy}: {zs}")
    return {"xy_mm":[float(v) for v in xy],"bottom_z_mm":zs[0],"top_z_mm":zs[1],"thickness_mm":zs[1]-zs[0]}


def rim_metrics(polygons):
    material=unary_union(polygons);rims=[];voids=[];webs=[]
    for p in polygons:
        for ring in p.interiors:
            hole=Polygon(ring);voids.append(hole);rims.append(float(p.exterior.distance(hole)))
    for a,b in itertools.combinations(voids,2):
        connector=shapely.shortest_line(a,b)
        require(connector.length>1e-6,"Actual void boundaries touch")
        if material.buffer(2e-5).covers(connector):webs.append(float(connector.length))
    return {"solid_regions":len(polygons),"closed_voids":len(voids),
            "minimum_closed_void_wall_mm":min(rims) if rims else None,
            "minimum_intervoid_solid_web_mm":min(webs) if webs else None,
            "material_area_mm2":float(material.area)}


def sampled_rims(mesh,minimum,zs):
    values=[]
    for z in sorted(set(round(float(z),6) for z in zs if mesh.bounds[0,2]<z<mesh.bounds[1,2])):
        r=rim_metrics(section(mesh,z));r["z_mm"]=z
        for key in ("minimum_closed_void_wall_mm","minimum_intervoid_solid_web_mm"):
            if r[key] is not None:require(r[key]>=minimum-.025,f"{key}={r[key]:.4f} below {minimum} at {z}")
        values.append(r)
    require(values,"No wall measurement samples")
    return {"required_mm":minimum,"samples":values,
            "scope":"Final-mesh in-plane closed-void distances; open mouths and all-surface normal thickness need separate checks"}


def moved_mesh(mesh,where):
    result=mesh.copy();result.apply_transform(pose_matrix(where));return result


def bearing_with_hull(fixed,moving,minimum,expected=None):
    result=bearing_witness(fixed,moving,minimum,expected);points=[]
    for za,fa in horizontal_faces(fixed,1):
        for zb,fb in horizontal_faces(moving,-1):
            if abs(za-zb)<1e-6:
                common=fa.intersect(fb)
                for face in common.Faces():
                    if face.Area()>1e-7:
                        vertices,_=face.tessellate(.01,.08);points.extend((v.x,v.y) for v in vertices)
    require(points,"No actual bearing footprint points")
    hull=MultiPoint(points).convex_hull;centre=moving.Center();point=Point(centre.x,centre.y)
    require(hull.contains(point),"Unloaded rigid part centre of mass is outside its bearing support hull")
    margin=float(hull.boundary.distance(point));require(margin>.001,"Part balances on its bearing hull edge")
    result.update(unloaded_contact_hull_margin_mm=margin,
                  support_hull_scope="Convex hull of actual contact patches; appropriate to a rigid axle bridging two supports",
                  centre_of_mass_xy_mm=[float(centre.x),float(centre.y)])
    return result


def bottom_area(shape):
    values=horizontal_faces(shape,-1);z=min(a for a,_ in values)
    return sum(float(f.Area()) for a,f in values if abs(a-z)<1e-6)


def fit_measure(base,moving,z,nominal):
    candidates=holes(section(base,z));require(candidates,"No closed socket at the fit-measurement height")
    outline=Polygon(max(section(moving,z),key=lambda p:p.area).exterior)
    cavity=min(candidates,key=lambda h:h.centroid.distance(outline.centroid))
    require(cavity.contains(outline),"Final posed mesh does not fit its complete socket")
    clearance=float(cavity.exterior.distance(outline.exterior))
    require(abs(clearance-nominal)<.015,f"Actual full-profile fit {clearance} differs from {nominal}")
    return {"measured_minimum_xy_clearance_mm_per_side":clearance,"nominal_mm_per_side":nominal,
            "z_mm":z,"insert_profile_area_mm2":float(outline.area),"socket_profile_area_mm2":float(cavity.area)}


def write_sections(directory,name,mesh,specs):
    panels=[]
    for i,(axis,value) in enumerate(specs[:4]):
        polygons=section(mesh,value,axis);shape=unary_union(polygons)
        xmin,ymin,xmax,ymax=shape.bounds;scale=min(540/(xmax-xmin),260/(ymax-ymin))
        x=(i%2)*600;y=60+(i//2)*330
        ox=x+300-scale*(xmin+xmax)/2;oy=y+180+scale*(ymin+ymax)/2
        paths=[]
        for poly in polygons:
            commands=[]
            for ring in [poly.exterior,*poly.interiors]:
                commands.append("M "+" L ".join(f"{ox+scale*a:.3f},{oy-scale*b:.3f}" for a,b in ring.coords)+" Z")
            paths.append(f'<path d="{" ".join(commands)}" fill="#66858c" stroke="#203b45" stroke-width=".8" fill-rule="evenodd"/>')
        panels.append(f'<text x="{x+20}" y="{y+25}" font-size="18">Final STL section: {"XYZ"[axis]}={value:.3f} mm</text>'+"".join(paths))
    text=('<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="750" viewBox="0 0 1200 750">'
          '<rect width="1200" height="750" fill="#f7f8f6"/><g font-family="sans-serif" fill="#203b45">'
          f'<text x="20" y="30" font-size="23">{html.escape(name)} — exported geometry sections</text>'
          '<text x="20" y="52" font-size="14">Independent panel scales; no photograph or physical-print claim.</text>'
          +"".join(panels)+'</g></svg>')
    (directory/(name+"-sections.svg")).write_text(text)



from fab3lib import opposed_planar_contact_area,directional_stop_witness

def _scoop(meshes,solids,entries,p,coupon=False):
    name='lip-section' if coupon else 'ribbed-scoop';m=meshes[name]
    dy=-p['front_y'] if coupon else 0;front=p['front_y']+dy
    ys=[front+p['nose_land']/2,front+p['nose_land']+p['nose_ramp']/2,front+p['nose_land']+p['nose_ramp']+2]
    floors=[ray_column(m,(0,y)) for y in ys]
    expected=[p['nose'],(p['nose']+p['floor'])/2,p['floor']]
    require(max(abs(a['thickness_mm']-b) for a,b in zip(floors,expected))<.025,'Actual scoop nose/ramp/floor columns mismatch')
    face=planar_surface(m,p['nose'],1)
    line=face.intersection(LineString([(0,front-1),(0,front+20)]))
    require(abs(line.length-p['nose_land'])<.025,'Actual exposed scoop leading land differs from configured width')
    require(line.length>=1.3-.02,'Actual exposed scoop leading land is below 1.3 mm')
    result={'floor_columns':floors,'actual_horizontal_leading_land_mm':float(line.length),
            'nose_thickness_mm':floors[0]['thickness_mm'],'source_profile':'Independent final STL triangles and ray hits'}
    if not coupon:
        cheeks=[]
        for y in [-55,-25,8]:
            row=intervals(m,p['floor']+2,0,y);require(len(row)==2,'Scoop cavity is interrupted')
            widths=[b-a for a,b in row];require(min(widths)>=p['wall']-.025,'Scoop complete sidewall too thin')
            cheeks.append({'y_mm':y,'widths_mm':widths,'central_opening_mm':row[1][0]-row[0][1]})
        rear=intervals(m,p['height']-1,1,0);require(len(rear)==1,'Expected one rear retaining wall')
        require(rear[0][1]-rear[0][0]>=p['wall']-.025,'Scoop rear wall too thin')
        grip=ray_column(m,(p['grip_width']/2-3,p['finger_y']))
        require(abs(grip['thickness_mm']-p['grip_height'])<.025,'Actual grip rail depth mismatch')
        plane=planar_surface(m,0,-1);rims=[]
        for pp in ([plane] if plane.geom_type=='Polygon' else plane.geoms):
            for ring in pp.interiors:rims.append(pp.exterior.distance(Polygon(ring)))
        require(len(rims)==1 and min(rims)>=5.4-.025,'Actual handle bed face rails are too narrow')
        top=planar_surface(m,p['grip_height'],1);holes_top=[Polygon(r) for q in ([top] if top.geom_type=='Polygon' else top.geoms) for r in q.interiors]
        require(len(holes_top)==1,'Grip opening missing from actual top face')
        radius=p['assessment_item_diameter']/2;probes=[]
        for y in [-78,-66,-40,0]:
            z=p['nose'] if y<=p['front_y']+p['nose_land'] else min(p['floor'],p['nose']+(p['floor']-p['nose'])*(y-p['front_y']-p['nose_land'])/p['nose_ramp'])
            sphere=cq.Solid.makeSphere(radius,cq.Vector(0,y,z+radius+1))
            v=float(solids[name].intersect(sphere).Volume());require(v<1e-6,'Configured loose item strikes scoop path')
            probes.append({'centre_mm':[0,y,z+radius+1],'intersection_mm3':v})
        rib_caps=[]
        start=p['front_y']+p['nose_land']+p['nose_ramp']+.4
        for ry in p['rib_y']:
            cap_z=p['front_wall_height']+(p['height']-p['front_wall_height'])*(ry-start)/(p['rear_y']-start)-2
            surface=planar_surface(m,cap_z,1);widths=[]
            for side in (-1,1):
                clip=planar_box(p['width']/2,-1000,1000,1000) if side>0 else planar_box(-1000,-1000,-p['width']/2,1000)
                cap=surface.intersection(clip);require(cap.geom_type=='Polygon' and cap.area>0,'Actual rib cap must be one exposed land per side')
                width=cap.bounds[2]-cap.bounds[0];require(width>=1.3-.025,'Actual exposed scoop rib cap below1.3 mm')
                widths.append(float(width))
            rib_caps.append({'y_mm':ry,'z_mm':cap_z,'actual_exposed_cap_widths_mm':widths})
        result.update(actual_rib_cap_lands=rib_caps,cheek_chords=cheeks,rear_wall_chord_mm=rear[0][1]-rear[0][0],grip_depth=grip,
                      actual_handle_closed_rim_min_mm=min(rims),item_path_samples=probes,
                      loading={'assumed_contents_g':p['assessment_contents_g'],'scope':'Unloaded bed footprint checked separately. This finite geometric path is not a flow, grip or carrying rating.'})
    return result

def _shoe(meshes,solids,entries,p,coupon=False):
    bname='clamp-section' if coupon else 'sanding-shoe';wname='clamp-wedge' if coupon else 'tapered-clamp-wedge'
    m=meshes[wname];bed=planar_surface(m,0,-1);top=planar_surface(m,p['wedge_height']+p['pull_extension'],1)
    nose=float(bed.intersection(LineString([(0,-2),(0,50)])).length)
    require(abs(nose-p['nose'])<.025 and nose>=5.4-.025,'Actual wedge bottom nose is too thin')
    cap=float(top.intersection(LineString([(0,-2),(0,50)])).length)
    require(abs(cap-p['nose']-p['taper']*p['wedge_height'])<.025,'Actual wedge cap taper mismatch')
    rows=[]
    for i,where in enumerate(entries[wname]['metadata']['assembly_poses']):
        moving=pose_shape(solids[wname],where);fixed=solids[bname]
        contact=directional_stop_witness(fixed,moving,(0,0,-1),minimum_contact_area_mm2=500)
        extraction=insertion_witness(fixed,moving,distances=(0,.2,2,8,20,35))
        posed=moved_mesh(m,where);probe_z=p['wedge_z']+5
        channel=intervals(meshes[bname],probe_z,0,where['translate_mm'][1]+(-1 if i else 1)*3)
        require(len(channel)==2,'Clamp must have two side cheeks')
        xgap=channel[1][0]-channel[0][1]
        require(abs(xgap-p['wedge_width']-2*p['side_clearance'])<.025,'Actual complete clamp lateral gap mismatch')
        cheeks=[b-a for a,b in channel];require(min(cheeks)>=5.4-.025,'Actual clamp side cheek too narrow')
        sign=-1 if i else 1;back=where['translate_mm'][1]
        paper=cq.Workplane('XY').box(p['wedge_width']-2,p['paper_thickness'],p['fence_height']-p['wedge_z'],centered=(True,True,False)).val().translate((0,back-sign*p['paper_thickness']/2,p['wedge_z']))
        va=float(paper.intersect(fixed).Volume());vb=float(paper.intersect(moving).Volume())
        aa,_=opposed_planar_contact_area(fixed,paper);ab,_=opposed_planar_contact_area(moving,paper)
        require(max(va,vb)<1e-6 and min(aa,ab)>400,'Configured abrasive segment does not contact both clamp faces without penetration')
        fingers=[]
        for flank in (-1,1):
            cy=back+sign*((cap+p['finger_approach']/2) if flank>0 else -p['finger_approach']/2)
            finger=cq.Workplane('XY').box(30,p['finger_approach'],6,centered=(True,True,False)).val().translate((0,cy,p['wedge_z']+p['wedge_height']+1))
            overlaps=[float(finger.intersect(q).Volume()) for q in (fixed,moving)]
            require(max(overlaps)<1e-6,'Configured finger approach to wedge head is obstructed')
            fingers.append({'centre_y_mm':cy,'depth_mm':p['finger_approach'],'intersection_mm3':overlaps})
        rows.append({'index':i,'inclined_ramp_contact':contact,'withdrawal_samples':extraction,'finger_approach_probes':fingers,
                     'actual_channel_width_mm':xgap,'side_clearance_mm':(xgap-p['wedge_width'])/2,
                     'side_cheek_widths_mm':cheeks,'abrasive_segment_contact_areas_mm2':[aa,ab],
                     'abrasive_segment_overlap_mm3':[va,vb]})
    return {'actual_wedge_bed_nose_width_mm':nose,'actual_wedge_cap_width_mm':cap,'clamps':rows,
            'retention':'Geometric downward wedge stop; compression/friction and abrasive wrap require physical trials. No positive pull-out retention.',
            'scope':'Rigid ideal abrasive segment, not abrasive compression or friction proof.'}

def validate(variant,p,directory):
    manifest=json.loads((directory/'exports.json').read_text());entries={q['name']:q for q in manifest['parts']}
    meshes={n:load_mesh(directory/q['stl']) for n,q in entries.items()}
    solids={n:cq.importers.importStep(str(directory/q['step'])).val() for n,q in entries.items()}
    if variant in ('ribbed-bench-scoop','scoop-lip-coupon'): checks=_scoop(meshes,solids,entries,p,variant.endswith('coupon'))
    elif variant in ('wedge-lock-sanding-shoe','sanding-clamp-coupon'): checks=_shoe(meshes,solids,entries,p,variant.endswith('coupon'))
    elif variant in ('gated-parts-hopper','hopper-gate-coupon'): checks=_hopper(meshes,solids,entries,p,variant.endswith('coupon'))
    else: checks=_easel(meshes,solids,entries,p,variant.endswith('coupon'))
    for name,m in meshes.items():
        height=m.bounds[1,2];write_sections(directory,name,m,[(2,.002),(2,height*.25),(2,height*.65),(2,height-.002)])
    return {'schema':1,'status':'PASS','family':'finishing-bench-systems','variant':variant,
            'mesh_sha256':{n:digest(directory/q['stl']) for n,q in entries.items()},
            'step_sha256':{n:digest(directory/q['step']) for n,q in entries.items()},'checks':checks,
            'scope':'Actual exported STL measurements and exact posed STEP contact/finite-path witnesses. Slicing and physical trials are separate gates.',
            'limitations':['Finite sections and rays are not a global minimum-normal-thickness proof.',
                           'Declared item, abrasive and panel dimensions are configured envelopes, not manufacturer measurements.',
                           'No printed fit, friction, flow, wear, strength or creep certification.']}


def _vertical_hits(mesh,xy):
    # Include shared triangle edges explicitly. Backend ray tracing can omit
    # a hit exactly on a gabled apex/tessellation vertex for a valid manifold.
    # This measures the actual final triangles; no geometry is repaired.
    tri=np.asarray(mesh.triangles);a=tri[:,0,:2];u=tri[:,1,:2]-a;v=tri[:,2,:2]-a
    delta=np.asarray(xy)-a;den=u[:,0]*v[:,1]-u[:,1]*v[:,0]
    good=np.abs(den)>1e-10;alpha=np.zeros(len(den));beta=np.zeros(len(den))
    alpha[good]=(delta[good,0]*v[good,1]-delta[good,1]*v[good,0])/den[good]
    beta[good]=(u[good,0]*delta[good,1]-u[good,1]*delta[good,0])/den[good]
    hit=good&(alpha>=-1e-8)&(beta>=-1e-8)&(alpha+beta<=1+1e-8)
    zs=sorted((tri[:,0,2]+alpha*(tri[:,1,2]-tri[:,0,2])+beta*(tri[:,2,2]-tri[:,0,2]))[hit])
    groups=[]
    for z in zs:
        if groups and abs(z-groups[-1][-1])<2e-5:groups[-1].append(float(z))
        else:groups.append([float(z)])
    return [round(float(np.mean(g)),6) for g in groups]

def _hopper(meshes,solids,entries,p,coupon=False):
    bn='gate-track-section' if coupon else 'hopper-body';gn='gate-section' if coupon else 'slide-gate'
    fixed=solids[bn];where=entries[gn]['metadata']['assembly_poses'][0];gate=pose_shape(solids[gn],where)
    gm=moved_mesh(meshes[gn],where);seat=4.8 if coupon else p['gate_seat']
    contact=bearing_witness(fixed,gate,p['gate_width']*p['gate_thickness']-.02,p['gate_width']*p['gate_thickness'])
    withdrawal=insertion_witness(fixed,gate,distances=(0,.2,3,12,20,40,100))
    ymid=(gm.bounds[0,1]+gm.bounds[1,1])/2
    row=intervals(meshes[bn],seat+10,0,ymid);require(len(row)==2,'Actual gate side guides must form one slot')
    gap=row[1][0]-row[0][1];require(abs(gap-p['gate_width']-2*p['gate_clearance'])<.025,'Actual gate lateral slot mismatch')
    frontback=intervals(meshes[bn],seat+10,1,p['gate_width']/2-1)
    plate_y=gm.bounds[:,1];minclear=[]
    for a,b in frontback:
        if b<=plate_y[0]+.001:minclear.append(plate_y[0]-b)
        if a>=plate_y[1]-.001:minclear.append(a-plate_y[1])
    require(len(minclear)>=2 and abs(min(minclear)-p['gate_clearance'])<.025,'Actual gate depth clearance mismatch')
    bed=planar_surface(meshes[gn],0,-1)
    holewall=[]
    for poly in ([bed] if bed.geom_type=='Polygon' else bed.geoms):
        for ring in poly.interiors:holewall.append(float(poly.exterior.distance(Polygon(ring))))
    if not coupon:require(holewall and min(holewall)>=3-.025,'Gate handhold actual rim too narrow')
    result={'gate_stop_contact':contact,'gate_withdrawal_samples':withdrawal,'actual_gate_slot_width_mm':gap,
            'actual_gate_y_clearances_mm':minclear,'handhold_minimum_rim_mm':min(holewall) if holewall else None,
            'gate_retention':'Gravity against bottom stop; open position hand held. No detent, latch or flow claim.'}
    if coupon:
        um=meshes['underbody-section'];samples=[]
        for xy in [(0,5),(0,20),(0,35)]:
            zs=_vertical_hits(um,xy);require(len(zs)==4 and abs(zs[1]-p['base_floor'])<.025 and abs(zs[2]-p['tunnel_apex'])<.025,'Actual underbody coupon gable geometry mismatch')
            require(zs[3]-zs[2]>=4.8-.025,'Actual underbody coupon stop/roof too thin')
            samples.append({'xy_mm':list(xy),'actual_vertical_hits_mm':zs})
        root=ray_column(um,(24,46));require(abs(root['thickness_mm']-p['front_support_height'])<.025,'Actual underbody transition outrigger must start on the print bed')
        result['underbody_orientation_coupon']=samples
        result['actual_transition_outrigger_column']=root
        vm=meshes['vault-section'];vr=[]
        for y in [2,15,28]:
            zs=_vertical_hits(vm,(0,y));require(len(zs)==4,'Vault coupon needs floor, void and retained feed floor')
            require(abs((zs[-1]-zs[-2])-p['vault_floor_ligament'])<.03,'Actual vault coupon floor ligament mismatch')
            vr.append({'y_mm':y,'actual_vertical_hits_mm':zs,'vertical_floor_ligament_mm':zs[-1]-zs[-2]})
        result['vault_orientation_coupon']=vr
        return result
    m=meshes[bn];slope=p['floor_rise']/(p['cavity_back_y']-p['outlet_y']);floors=[]
    webrows=[]
    for y in [-30,0,35,p['cavity_back_y']+p['wall']-.01]:
        intervals_at=intervals(m,20,0,y);require(len(intervals_at)==len(p['vault_centres'])+1,'Actual rear underfloor passage count mismatch')
        widths=[b-a for a,b in intervals_at];require(min(widths)>=5.4-.03,'Actual underfloor ribs/walls too thin')
        webrows.append({'y_mm':y,'z_mm':20,'actual_solid_widths_mm':widths})
    for y in [p['outlet_y']+.01,-65,-40,0,35]:
        zs=_vertical_hits(m,(0,y));require(len(zs)==4,'Hopper floor/gabled roof must retain four separated vertical surfaces')
        expected=p['front_floor']+slope*(y-p['outlet_y'])
        roof=expected-p['vault_floor_ligament'] if y>=p['vault_start_y'] else p['tunnel_apex']
        require(abs(zs[-1]-expected)<.03 and abs(zs[-2]-roof)<.03,'Actual hopper sloping floor or gabled roof mismatch')
        ligament=zs[-1]-zs[-2];required=8 if y<p['vault_start_y'] else 6.4
        require(ligament>=required-.025,'Actual hopper outlet or low-load feed-floor ligament is too thin')
        floors.append({'y_mm':y,'vertical_hits_mm':zs,'floor_to_tunnel_roof_mm':ligament})
    actual_slope=(floors[-1]['vertical_hits_mm'][-1]-floors[-2]['vertical_hits_mm'][-1])/(floors[-1]['y_mm']-floors[-2]['y_mm'])
    actual_normal=min(r['floor_to_tunnel_roof_mm'] for r in floors if r['y_mm']>=p['vault_start_y'])/math.sqrt(1+actual_slope**2)
    require(actual_normal>=5.4-.025,'Actual low-load ramp-following floor normal ligament below5.4 mm')
    roof_geometry=[]
    for hole in holes(section(m,35,1)):
        pts=np.asarray(hole.exterior.coords);xmin,xmax=pts[:,0].min(),pts[:,0].max();apex=pts[:,1].max()
        left=pts[np.abs(pts[:,0]-xmin)<.01,1].max();right=pts[np.abs(pts[:,0]-xmax)<.01,1].max();half=(xmax-xmin)/2
        require(abs((apex-left)/half-1)<.015 and abs((apex-right)/half-1)<.015,'Actual underfloor vault cross-roof is not45 degrees')
        roof_geometry.append({'actual_span_mm':2*half,'actual_apex_z_mm':float(apex),'actual_eave_z_mm':[float(left),float(right)]})
    require(len(roof_geometry)==len(p['vault_centres']),'Actual vaulted passage section count mismatch')
    outlet=intervals(m,p['front_floor']+8,0,p['outlet_y']+.01)
    require(len(outlet)==2,'Hopper outlet is blocked or divided')
    mouth=outlet[1][0]-outlet[0][1];require(abs(mouth-p['throat_width'])<.03,'Actual projected hopper mouth differs from throat')
    cheeks=[b-a for a,b in outlet];require(min(cheeks)>=p['spout_wall']-.03,'Actual outlet cheeks too thin')
    # The top horizontal foot face contains real narrow exterior bands.
    bedface=planar_surface(m,0,-1);borders=[]
    for q in section(m,p['base_floor']+.002):
        outline=Polygon(q.exterior);require(bedface.contains(outline),'Actual hopper upper-body footprint reaches outside its base')
        border=float(bedface.exterior.distance(outline.exterior))
        require(border>=1.3-.025,'Actual hopper upper-body-to-foot border below1.3 mm')
        borders.append(border)
    footface=planar_surface(m,p['base_floor'],1)
    sidebands=footface.intersection(LineString([(-70,35),(70,35)]))
    bands=[g.length for g in (list(sidebands.geoms) if hasattr(sidebands,'geoms') else [sidebands]) if g.geom_type=='LineString']
    require(min(bands)>=1.3-.025,'Actual exposed hopper side-foot band below1.3 mm')
    tray=pose_shape(solids['catch-tray'],entries['catch-tray']['metadata']['assembly_poses'][0])
    traycontact=bearing_witness(fixed,tray,1000,bottom_area(tray))
    traywithdraw=insertion_witness(fixed,tray,axis=(0,-1,0),distances=(0,.2,5,20,50,90))
    trayrim=sampled_rims(meshes['catch-tray'],p['tray_wall'],[p['tray_floor']+.01,p['tray_height']-.01])
    raised=gate.translate((0,0,20));radius=p['assessment_item_diameter']/2;items=[]
    for y in [-86,-80,-77,-65,-50,-37,0,35]:
        z=p['front_floor']+slope*(y-p['outlet_y'])+radius+2
        sphere=cq.Solid.makeSphere(radius,cq.Vector(0,y,z))
        hits=[float(sphere.intersect(a).Volume()) for a in (fixed,raised,tray)]
        require(max(hits)<1e-6,'Assessed item collides along an open-gate centre path')
        items.append({'centre_mm':[0,y,z],'intersection_mm3':hits})
    result.update(floor_and_outlet_ligament_samples=floors,actual_underfloor_rib_sections=webrows,minimum_vault_floor_normal_ligament_mm=actual_normal,actual_vault_roof_sections=roof_geometry,
                  illustrative_floor_stress_demand={'load_N':p['assessment_contents_g']*.00981,'assumed_spread_width_mm':20,'span_mm':roof_geometry[0]['actual_span_mm'],'normal_thickness_mm':actual_normal,
                    'bending_stress_MPa':(p['assessment_contents_g']*.00981*roof_geometry[0]['actual_span_mm']/4)/(20*actual_normal**2/6),
                    'scope':'Conservative simply-supported flat20mm strip carrying the complete configured loose-parts load at midspan. No material allowable or safety factor; not a strength or print certification. Actual gabled floor thickens away from its centre.'},projected_outlet_width_mm=mouth,outlet_side_solid_widths_mm=cheeks,
                  actual_top_foot_band_widths_mm=bands,complete_upper_body_to_foot_border_mm=borders,catch_tray_bearing=traycontact,catch_tray_forward_withdrawal=traywithdraw,
                  catch_tray_rims=trayrim,gate_open20_item_path_samples=items,
                  measured_floor_angle_deg=math.degrees(math.atan((floors[-1]['vertical_hits_mm'][-1]-floors[0]['vertical_hits_mm'][-1])/(floors[-1]['y_mm']-floors[0]['y_mm']))),
                  scope='Actual outlet/roof/floor/guide sections. The27.5-degree floor may require agitation; neither bridging nor gravity flow is qualified.')
    return result


def _easel(meshes,solids,entries,p,coupon=False):
    if coupon:
        fixed=solids['angle-seat-section'];where=entries['cradle-root-section']['metadata']['assembly_poses'][0]
        root=pose_shape(solids['cradle-root-section'],where)
        require(abs(meshes['cradle-root-section'].extents[2]-p['plate_thickness'])<.025,'Actual cradle-root coupon must contain no cropped toe remnant')
        contact=directional_stop_witness(fixed,root,(0,-1,0),minimum_contact_area_mm2=100)
        t=math.radians(45);withdraw=insertion_witness(fixed,root,axis=(math.cos(t),math.sin(t),0),distances=(0,.2,5,15,35))
        m=meshes['angle-seat-section'];r=ray_column(m,(32-p['seat_length']*math.cos(t)+12*math.cos(t)-3*math.sin(t),p['receiver_height']-p['seat_length']*math.sin(t)-17+12*math.sin(t)+3*math.cos(t)));require(abs(r['thickness_mm']-p['pocket_back'])<.03,'Coupon actual blind backwall mismatch')
        return {'actual_blind_back':r,'configured_hand_press_contact':contact,'withdrawal':withdraw,
                'scope':'Actual45-degree seat crop and cradle root. Push/withdraw in the coupon plane by hand; full-product gravity at all settings is tested separately.'}
    base=solids['easel-foot'];bm=meshes['easel-foot'];cheeks=[];seats=[];wallrows=[]
    footprint=planar_surface(bm,0,-1)
    rails=[Polygon(q.exterior) for q in section(bm,p['base_floor']+.002)]
    rail_borders=[]
    for rail in rails:
        require(footprint.contains(rail),'Actual easel rail footprint overhangs the bed footprint')
        margin=footprint.exterior.distance(rail.exterior)
        require(margin>=1.3-.025,'Actual easel rail border below1.3 mm')
        rail_borders.append(float(margin))
    for name in ['left-receiver','right-receiver']:
        where=entries[name]['metadata']['assembly_poses'][0];s=pose_shape(solids[name],where);cheeks.append(s)
        contact=bearing_witness(base,s,1500)
        withdrawal=insertion_witness(base,s,distances=(0,.2,2,12,20,60))
        mm=moved_mesh(meshes[name],where)
        # Actual closed socket boundary at a height within the root.
        z=p['base_floor']+3;voids=holes(section(bm,z));profiles=section(mm,z)
        matches=[]
        for pp in profiles:
            outline=Polygon(pp.exterior);hole=min(voids,key=lambda h:h.centroid.distance(outline.centroid))
            require(hole.contains(outline),'Receiver root does not fit actual socket')
            gap=hole.exterior.distance(outline.exterior);require(abs(gap-p['fit_clearance'])<.025,'Actual receiver root clearance mismatch')
            matches.append(float(gap))
        seats.append({'part':name,'bearing':contact,'withdrawal':withdrawal,'actual_root_clearances_mm':matches})
        bed=planar_surface(meshes[name],0,-1);top=planar_surface(meshes[name],p['receiver_thickness'],1)
        pockets=bed.difference(top);voids=[q for q in (pockets.geoms if hasattr(pockets,'geoms') else [pockets]) if q.area>1]
        require(len(voids)==3,'Actual receiver top must expose three distinct blind slots')
        distances=[a.distance(b) for a,b in itertools.combinations(voids,2)]
        require(min(distances)>=6-.03,'Actual receiver interslot web is too thin')
        mouth=top.intersection(LineString([(-100,p['receiver_height']-.002),(100,p['receiver_height']-.002)]))
        lands=[g.length for g in (mouth.geoms if hasattr(mouth,'geoms') else [mouth]) if g.geom_type=='LineString' and g.length>1e-4]
        require(len(lands)==4 and min(lands)>=6-.03,'Actual receiver exposed mouth lands too narrow')
        for angle,opening in zip(p['angles'],p['station_y']):
            t=math.radians(angle);c=math.cos(t);sn=math.sin(t)
            x=opening-p['seat_length']*c+12*c-3*sn;y=p['receiver_height']-p['seat_length']*sn+12*sn+3*c
            if name=='right-receiver':x=-x
            column=ray_column(meshes[name],(x,y));require(abs(column['thickness_mm']-p['pocket_back'])<.025,'Actual blind slot backwall mismatch')
            wallrows.append({'part':name,'angle_deg':angle,'backwall':column})
        wallrows.append({'part':name,'actual_interslot_web_mm':min(distances),'actual_top_mouth_land_widths_mm':lands})
    fixed=cheeks[0].fuse(cheeks[1]);cradle=solids['panel-cradle'];settings=[]
    bed=planar_surface(bm,0,-1);hull=bed.convex_hull
    fixedvolumes=[(base.Volume(),base.Center()),*( (s.Volume(),s.Center()) for s in cheeks)]
    boardlocal=cq.Workplane('XY').box(p['panel_width'],p['panel_height'],p['panel_thickness'],centered=(True,False,False)).val().translate((0,p['toe_y'],p['plate_thickness']))
    for angle in p['angles']:
        where=entries['panel-cradle']['metadata']['angle_poses'][str(angle)]
        require(where['rotate_xyz_deg']==[angle,0,0],'Declared angle pose mismatch')
        s=pose_shape(cradle,where);board=pose_shape(boardlocal,where)
        t=math.radians(angle);along=np.array([0,math.cos(t),math.sin(t)]);normal=np.array([0,-math.sin(t),math.cos(t)])
        contacts=[]
        for c in cheeks:
            ct=directional_stop_witness(c,s,(0,0,-1),minimum_contact_area_mm2=100)
            patches=ct['planar_contact_patches'];rootarea=sum(q['area_mm2'] for q in patches if np.dot(q['normal_from_fixed'],along)>.999)
            backarea=sum(q['area_mm2'] for q in patches if np.dot(q['normal_from_fixed'],normal)>.999)
            require(rootarea>=30 and backarea>=100,'Each actual indexed cheek requires both root stop and rear support')
            ct.update(root_stop_contact_area_mm2=rootarea,rear_support_contact_area_mm2=backarea);contacts.append(ct)
        require(float(base.intersect(s).Volume())<1e-6,'Indexed cradle strikes foot')
        path=insertion_witness(fixed,s,axis=tuple(along),distances=(0,.2,4,12,26,50))
        boardct=directional_stop_witness(s,board,(0,0,-1),minimum_contact_area_mm2=1000)
        roots=sum(q['area_mm2'] for q in boardct['planar_contact_patches'] if np.dot(q['normal_from_fixed'],along)>.999)
        backs=sum(q['area_mm2'] for q in boardct['planar_contact_patches'] if np.dot(q['normal_from_fixed'],normal)>.999)
        require(roots>=p['panel_width']*p['panel_thickness']-.02 and backs>1000,'Configured panel lacks actual toe/back support')
        require(max(float(board.intersect(q).Volume()) for q in [base,*cheeks])<1e-6,'Configured panel strikes support structure')
        volumes=[*fixedvolumes,(s.Volume(),s.Center())];total=sum(v for v,_ in volumes)
        com=np.sum([v*np.asarray(c.toTuple()) for v,c in volumes],axis=0)/total
        point=Point(com[:2]);require(hull.contains(point),'Empty configured assembly COM outside foot')
        mass=total/1000*p['assumed_solid_density_g_cc'];bcom=np.asarray(board.Center().toTuple())
        loaded=(com*mass+bcom*p['panel_mass_g'])/(mass+p['panel_mass_g'])
        lp=Point(loaded[:2]);require(hull.contains(lp),'Assumed-load assembly COM outside foot')
        settings.append({'angle_deg':angle,'declared_cradle_pose':where,'cheek_contacts':contacts,'along_slot_withdrawal':path,
                         'configured_panel_contact':boardct,'panel_toe_contact_area_mm2':roots,'panel_back_contact_area_mm2':backs,
                         'empty_uniform_solid_com_mm':com.tolist(),'empty_support_hull_margin_mm':float(hull.boundary.distance(point)),
                         'assumed_load_com_mm':loaded.tolist(),'assumed_load_support_hull_margin_mm':float(hull.boundary.distance(lp)),
                         'assumed_print_mass_g':mass,'assumed_panel_mass_g':p['panel_mass_g']})
    cm=meshes['panel-cradle'];rim=sampled_rims(cm,12,[.002,p['plate_thickness']-.002])
    toe=planar_surface(cm,p['toe_height'],1);toe_depth=toe.intersection(LineString([(0,-1),(0,140)])).length
    require(abs(toe_depth-p['toe_depth'])<.025 and toe_depth>=5.4,'Actual panel stop cap too thin')
    return {'actual_rail_to_base_border_mm':rail_borders,'receiver_base_seats':seats,'actual_receiver_walls':wallrows,'retained_angle_settings':settings,
            'actual_frame_rims':rim,'actual_toe_cap_width_mm':float(toe_depth),
            'stability_scope':'Horizontal rigid desktop; actual support hull from STL bed. Empty COM assumes uniform solid density, loaded COM adds configured panel mass; infill, adhesion, sliding, hand forces and printed strength remain unqualified.'}
