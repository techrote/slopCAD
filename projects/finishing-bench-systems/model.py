"""Finishing Bench Systems — Collection III, experimental editable CAD.

Millimetres; X width, +Y rear, +Z print-up. Each export is one solid on Z=0.
Pose rotations are X then Y then Z about export origin, then translation.
"""
from __future__ import annotations
import importlib.util
import math
from pathlib import Path
import cadquery as cq
from shapely.geometry import Polygon, box as polygon_box
from shapely.geometry.polygon import orient

VARIANTS = ['ribbed-bench-scoop','wedge-lock-sanding-shoe','gated-parts-hopper','indexed-panel-easel',
            'scoop-lip-coupon','sanding-clamp-coupon','hopper-gate-coupon','easel-seat-coupon']
PRODUCTS=VARIANTS[:4]

def require(ok,msg):
    if not ok: raise ValueError(msg)
def wire(points,z=0): return cq.Workplane('XY',origin=(0,0,z)).polyline(points).close().val()
def prism(points,height,z=0): return cq.Solid.extrudeLinear(wire(points,z),[],cq.Vector(0,0,height))
def box(w,d,h,z=0,x=0,y=0): return cq.Workplane('XY').box(w,d,h,centered=(True,True,False)).val().translate((x,y,z))
def yz(points,width,x=0): return cq.Workplane('YZ').polyline(points).close().extrude(width).val().translate((x-width/2,0,0))
def xz(points,depth,y=0): return cq.Workplane('XZ').polyline(points).close().extrude(depth).val().translate((0,y+depth/2,0))
def loft(items): return cq.Solid.makeLoft([wire(points,z) for z,points in items],ruled=True)
def fuse(parts):
    value=parts[0]
    for item in parts[1:]: value=value.fuse(item)
    return value.clean()
def offset(points,d):
    p=orient(Polygon(points).buffer(d,join_style='mitre'),sign=1)
    require(p.geom_type=='Polygon' and p.is_valid and not p.is_empty,'Offset collapsed profile')
    return list(p.exterior.coords)[:-1]
def clipped(w,d,c,y=0):
    a,b=w/2,d/2
    require(c>=1.3 and c<min(w,d)/2,'Faceted corner land must fit outline')
    return [(-a+c,y-b),(a-c,y-b),(a,y-b+c),(a,y+b-c),(a-c,y+b),(-a+c,y+b),(-a,y+b-c),(-a,y-b+c)]
def pose(translate=(0,0,0),rotate=(0,0,0)): return {'translate_mm':list(translate),'rotate_xyz_deg':list(rotate)}
def part(name,shape,purpose,poses=None,**meta):
    poses=poses or [pose()]
    return {'name':name,'shape':shape.clean(),'metadata':{'purpose':purpose,
        'design_class':'product','physical_status':'Experimental / Draft / HOLD; unprinted',
        'print_orientation':'As exported; broad Z=0 face on bed; +Z up',
        'nozzle_start_mm':.6,'layer_start_mm':.24,'supports':'None intended; retained orientation requires actual slicer inspection',
        'quantity':len(poses),'assembly_poses':poses,**meta}}

def _scoop_shape(p):
    require(p['wall']>=4.2 and p['floor']>=4.8,'Scoop walls need at least 4.2 mm and floor at least 4.8 mm')
    require(p['nose']>=2.4 and p['nose_land']>=1.8,'Scoop nose and leading land are too thin')
    require(p['grip_width']-p['finger_width']>=10.8 and p['grip_height']>=12,'Scoop grip rails need at least 5.4 mm and 12 mm depth')
    require(p['height']>=p['grip_height']+12 and p['front_y']+25<p['rear_y'],'Scoop bowl or handle transition is too shallow')
    w=p['width'];front=p['front_y'];rear=p['rear_y'];floor=p['floor'];wall=p['wall']
    outline=clipped(w,rear-front,6,(rear+front)/2)
    floor_shape=prism(outline,floor)
    ramp_end=front+p['nose_land']+p['nose_ramp']
    mask=yz([(front-1,0),(rear+1,0),(rear+1,floor),(ramp_end,floor),
             (front+p['nose_land'],p['nose']),(front-1,p['nose'])],w+20)
    floor_shape=floor_shape.intersect(mask)
    cavity=box(w-2*wall,rear-front+20,p['height']+4,-1,y=(rear+front)/2-wall-10)
    walls=prism(outline,p['height']).cut(cavity)
    wall_start=ramp_end+.4
    walls=walls.intersect(box(w+20,rear-wall_start+2,p['height']+2,0,y=(rear+wall_start)/2+1))
    top=yz([(wall_start,0),(rear+2,0),(rear+2,p['height']),
            (rear-wall,p['height']),(wall_start,p['front_wall_height'])],w+20)
    walls=walls.intersect(top)
    grip_front=rear-wall/2;grip_back=p['grip_end_y'];gw=p['grip_width']
    grip=prism(clipped(gw,grip_back-grip_front,5,(grip_front+grip_back)/2),p['grip_height'])
    grip=grip.cut(prism(clipped(p['finger_width'],p['finger_length'],3,p['finger_y']),p['grip_height']+2,-1))
    braces=[]
    for side in [-1,1]:
        braces.append(yz([(rear-4,0),(rear+22,0),(rear+22,p['grip_height']),
                          (rear-4,p['height'])],6,side*(gw/2-3)))
        for y0 in p['rib_y']:
            ztop=p['front_wall_height']+(p['height']-p['front_wall_height'])*(y0-wall_start)/(rear-wall_start)
            xx=w/2-.4
            r=xz([(xx,0),(xx+p['rib_projection'],0),(xx+p['rib_projection'],5.4),
                  (xx+1.8,ztop-2),(xx,ztop-2)],6,y0)
            if side<0:r=r.mirror('YZ')
            braces.append(r)
    return fuse([floor_shape,walls,grip,*braces])

def _scoop(p,coupon=False):
    shape=_scoop_shape(p)
    if coupon:
        shape=shape.intersect(box(40,20,p['height']+1,0,y=p['front_y']+10)).translate((0,-p['front_y'],0))
        return [part('lip-section',shape,'Actual scoop nose and ramp; original print orientation',design_class='coupon',
                     critical_z_mm=[p['nose'],p['floor']],coupon_for='ribbed-bench-scoop')]
    return [part('ribbed-scoop',shape,'Faceted low-mouth scoop with robust lip, deep grip rails and structural ribs',
                 critical_z_mm=[p['nose'],p['floor'],p['grip_height'],p['height']],colour='#bb7846',
                 loading_assumptions={'contents_g':p['assessment_contents_g'],'item_diameter_mm':p['assessment_item_diameter'],
                   'scope':'Cold loose-parts bench handling; no hot chips, powered machinery or rated lifting'})]

def _wedge_dims(p):
    require(p['width']>=p['wedge_width']+12 and p['floor']>=7.2,'Sanding shoe requires 6 mm side cheeks and 7.2 mm sole')
    require(p['nose']>=5.4 and p['wedge_height']>=14,'Clamp wedge must retain a substantial nose and height')
    require(p['pull_extension']>=8,'Wedge grip extension must be at least8 mm')
    require(.15<=p['paper_thickness']<=1.0,'Measure abrasive thickness; admitted reference range is 0.15–1.0 mm')
    require(.2<=p['side_clearance']<=.7,'Wedge side clearance must be 0.2–0.7 mm per side')
    require(.15<=p['taper']<=.4,'Wedge taper outside admitted range')
    require(p['fence']>=5.4 and p['wedge_z']>=p['floor']+1.3,'Wedge floor gap and fence must remain substantial')
    require(p['fence_height']>=p['wedge_z']+p['wedge_height']-3,'Fence must contain the clamping contact')
    back=-p['length']/2+p['fence']+p['paper_thickness']
    return {'back':back,'ramp_y':back+p['nose'],'top_y':back+p['nose']+p['taper']*p['wedge_height']}

def _wedge_shape(p):
    cap=p['nose']+p['taper']*p['wedge_height']
    taper=yz([(0,0),(p['nose'],0),(cap,p['wedge_height']),(0,p['wedge_height'])],p['wedge_width'])
    head=box(p['wedge_width'],cap,p['pull_extension'],p['wedge_height'],y=cap/2)
    return taper.fuse(head).clean()
def _shoe_shape(p):
    d=_wedge_dims(p);w=p['width'];l=p['length'];h=p['fence_height'];f=p['floor']
    base=prism(clipped(w,l,5),f)
    gp=clipped(w-14,l-50,7);gt=clipped(w-30,l-66,6)
    grip=loft([(f,gp),(p['grip_height'],gt)])
    ends=[]
    for side in [-1,1]:
        e=box(w,p['end_depth'],h,0,y=-l/2+p['end_depth']/2)
        ywall=-l/2+p['fence'];zlo=f;zhi=h+3
        yr=lambda z:d['ramp_y']+p['taper']*(z-p['wedge_z'])
        cutter=yz([(ywall,zlo),(yr(zlo),zlo),(yr(zhi),zhi),(ywall,zhi)],p['wedge_width']+2*p['side_clearance'])
        e=e.cut(cutter)
        if side>0:e=e.mirror('XZ')
        ends.append(e)
    return fuse([base,grip,*ends])

def _shoe(p,coupon=False):
    d=_wedge_dims(p);body=_shoe_shape(p);wedge=_wedge_shape(p)
    placements=[pose((0,d['back'],p['wedge_z'])),pose((0,-d['back'],p['wedge_z']),(0,0,180))]
    if coupon:
        body=body.intersect(box(p['width']+1,p['coupon_depth'],p['grip_height']+2,0,y=-p['length']/2+p['coupon_depth']/2)).translate((0,p['length']/2,0))
        return [part('clamp-section',body,'Actual complete end clamp and side cheeks',design_class='coupon',coupon_for='wedge-lock-sanding-shoe',critical_z_mm=[p['floor'],p['fence_height']]),
                part('clamp-wedge',wedge,'Full production wedge fitting the clamp section',
                     [pose((0,d['back']+p['length']/2,p['wedge_z']))],design_class='coupon',critical_z_mm=[p['wedge_height'],p['wedge_height']+p['pull_extension']])]
    return [part('sanding-shoe',body,'Flat sole, raised palm grip and accessible paired tapered clamps',critical_z_mm=[p['floor'],p['fence_height'],p['grip_height']],colour='#687e83'),
            part('tapered-clamp-wedge',wedge,'Blunt tapered wedge; friction retains abrasive and requires physical trials',placements,
                 critical_z_mm=[p['wedge_height'],p['wedge_height']+p['pull_extension']],colour='#d59143',retention='Friction from abrasive compression; positive downwards geometric stop, no pull-out lock')]


def build(variant,p):
    require(variant in VARIANTS,'Unknown Finishing Bench Systems variant')
    if variant in ('ribbed-bench-scoop','scoop-lip-coupon'): return _scoop(p,variant.endswith('coupon'))
    if variant in ('wedge-lock-sanding-shoe','sanding-clamp-coupon'): return _shoe(p,variant.endswith('coupon'))
    if variant in ('gated-parts-hopper','hopper-gate-coupon'): return _hopper(p,variant.endswith('coupon'))
    return _easel(p,variant.endswith('coupon'))

def validate_exports(variant,p,directory):
    path=Path(__file__).with_name('verify.py');spec=importlib.util.spec_from_file_location('finishing_bench_verify',path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module.validate(variant,p,Path(directory))


def _hopper_dims(p):
    require(p['base_floor']>=4.8 and p['wall']>=5,'Hopper base and reservoir walls must be at least 4.8 and 5 mm')
    require(p['throat_width']>=p['assessment_item_diameter']+12,'Hopper throat needs at least 12 mm total item clearance')
    require(.2<=p['gate_clearance']<=.7 and p['gate_thickness']>=4.2,'Gate thickness or sliding clearance outside admitted range')
    require(p['front_floor']-p['tunnel_apex']>=8 and p['gate_seat']-p['tunnel_apex']>=4.8,'Hopper gable roof/stop ligament is too thin')
    require(p['height']>=p['front_floor']+p['floor_rise']+18,'Hopper rear cavity must retain at least 18 mm usable depth')
    require(p['tray_wall']>=3.6 and p['tray_floor']>=3.6 and p['tray_height']>=15,'Receiving tray must have substantial walls/floor')
    require(p['gate_width']>=p['throat_width']+8,'Gate needs at least 4 mm lateral cover beyond outlet')
    require(0<p['assessment_contents_g']<=300 and 0<p['assessment_item_diameter']<=10,'Hopper assessed load is limited to small cold loose parts')
    slope=p['floor_rise']/(p['cavity_back_y']-p['outlet_y'])
    require(p['vault_floor_ligament']>=6.4 and p['vault_floor_ligament']/math.sqrt(1+slope*slope)>=5.4,'Hopper low-load feed floor needs at least6.4 mm vertical and5.4 mm normal ligament')
    centres=sorted(p['vault_centres']);half=p['vault_half_width']
    require(len(centres)>=1 and (len(centres)==1 or min(b-a-2*half for a,b in zip(centres,centres[1:]))>=5.4),'Hopper underfloor vault webs must be at least5.4 mm')
    require(max(abs(x) for x in centres)+half<=p['reservoir_width']/2-p['reservoir_rear_corner']-5.4,'Hopper vaults leave insufficient outer wall')
    require(p['vault_start_y']<=p['front_gable_end_y']-3 and p['vault_end_y']>=p['cavity_back_y']+p['wall']+1,'Hopper vaults need front overlap and open rear inspection ports')
    return {'slope':slope,'gate_y':p['outlet_y']-p['gate_clearance'],
            'guide_front_y':p['outlet_y']-2*p['gate_clearance']-p['gate_thickness'],
            'plate_height':p['height']-p['gate_seat']+4}

def _gate_shape(p,d):
    w=p['gate_width'];h=d['plate_height'];tab=p['pull_width']
    points=[(-w/2,0),(w/2,0),(w/2,h),(tab/2,h+8),(tab/2,h+14),(-tab/2,h+14),(-tab/2,h+8),(-w/2,h)]
    gate=prism(points,p['gate_thickness'])
    cut=prism(clipped(p['pull_hole_width'],6,1.5,h+8),p['gate_thickness']+2,-1)
    return gate.cut(cut).clean()

def _hopper_shape(p,d):
    h=p['height'];oy=p['outlet_y'];wall=p['wall'];f=p['base_floor']
    aa=p['base_width']/2;ymin=p['base_y']-p['base_depth']/2;ymax=p['base_y']+p['base_depth']/2;rc=p['base_rear_corner']
    require(rc>=1.3,'Hopper base rear corner facet must remain substantial')
    foot=prism([(-aa+8,ymin),(aa-8,ymin),(aa,ymin+8),(aa,ymax-rc),(aa-rc,ymax),(-aa+rc,ymax),(-aa,ymax-rc),(-aa,ymin+8)],f)
    a=p['throat_width']/2;inner=p['reservoir_width']/2-wall
    flow=[(-a,oy-8),(a,oy-8),(a,-37),(inner,24),(inner,p['cavity_back_y']),(-inner,p['cavity_back_y']),(-inner,24),(-a,-37)]
    exterior=Polygon(offset(flow,wall)).intersection(polygon_box(-1000,oy,1000,1000))
    require(exterior.geom_type=='Polygon' and exterior.is_valid,'Invalid tapered hopper exterior')
    reservoir=prism(list(exterior.exterior.coords)[:-1],h)
    # Rear facets stay broad enough around the open service arch.
    aa=p['reservoir_width']/2;back=p['cavity_back_y']+wall;rc=p['reservoir_rear_corner']
    for sign in [-1,1]:
        triangle=prism([(sign*aa,back),(sign*(aa-rc),back),(sign*aa,back-rc)],h+2,-1)
        reservoir=reservoir.cut(triangle)
    spout=box(p['throat_width']+2*p['spout_wall'],-52-oy,h,0,y=(oy-52)/2)
    body=fuse([foot,reservoir,spout])
    ymin=oy-10;ymax=p['cavity_back_y']+10;z=lambda y:p['front_floor']+d['slope']*(y-oy)
    ramp=yz([(ymin,z(ymin)),(ymax,z(ymax)),(ymax,h+5),(ymin,h+5)],p['base_width']+10)
    body=body.cut(prism(flow,h+5).intersect(ramp))
    half=p['gate_width']/2;clear=p['gate_clearance'];gf=d['guide_front_y'];outer=half+clear+p['guide_wall']
    for side in [-1,1]:
        sidewall=box(p['guide_wall'],12,h+4,0,x=side*(half+clear+p['guide_wall']/2),y=gf+6)
        lip=box(outer-(half-p['guide_overlap']),p['guide_lip'],h+4,0,
                x=side*(outer+half-p['guide_overlap'])/2,y=gf-p['guide_lip']/2)
        body=body.fuse(sidewall).fuse(lip)
    stop=box(2*outer,-77.9-(gf-p['guide_lip']),p['gate_seat'],0,y=(-77.9+gf-p['guide_lip'])/2)
    body=body.fuse(stop)
    y0=p['base_y']-p['base_depth']/2-4;y1=p['front_gable_end_y']
    tunnel=xz([(-p['tunnel_half_width'],f),(p['tunnel_half_width'],f),(0,p['tunnel_apex'])],y1-y0,(y0+y1)/2)
    body=body.cut(tunnel)
    for centre in p['vault_centres']:
        sections=[]
        # Void width follows the useful funnel, reducing dead exterior wedges
        # while retaining substantial sidewalls and a45-degree cross roof.
        cap_y=-37+(p['vault_half_width']-a)*61/(inner-a)
        ys=sorted(set([p['vault_start_y'],p['vault_end_y'],*[y for y in [-37,cap_y,24] if p['vault_start_y']<y<p['vault_end_y']]]))
        for y in ys:
            width=min(p['vault_half_width'],a if y<=-37 else inner if y>=24 else a+(inner-a)*(y+37)/61)
            apex=p['front_floor']+d['slope']*(y-oy)-p['vault_floor_ligament']
            require(apex-width>f,'Vault eave must remain above the base floor')
            points=[(centre-width,f),(centre+width,f),(centre+width,apex-width),(centre,apex),(centre-width,apex-width)]
            sections.append(cq.Workplane('XZ',origin=(0,y,0)).polyline(points).close().val())
        body=body.cut(cq.Solid.makeLoft(sections,ruled=True))
    # These continuous outriggers prevent the narrow front guides/spout from
    # first appearing unsupported above the gabled undercut.
    inner=p['front_support_inner_x'];support_rear=p['front_gable_end_y']+2;depth=support_rear-(gf-p['guide_lip'])
    require(outer-inner>=5.4,'Front hopper outriggers need at least5.4 mm structural width')
    for side in [-1,1]:
        body=body.fuse(box(outer-inner,depth,p['front_support_height'],0,side*(outer+inner)/2,(support_rear+gf-p['guide_lip'])/2))
    return body.clean()

def _tray_shape(p):
    a=p['tray_neck_half'];mouth=p['tray_catch_half']
    outline=[(-32,-115),(32,-115),(36,-111),(36,-95),(mouth,-88),(mouth,-78),(a,-56),(a,-40),
             (-a,-40),(-a,-56),(-mouth,-78),(-mouth,-88),(-36,-95),(-36,-111)]
    return prism(outline,p['tray_height']).cut(prism(offset(outline,-p['tray_wall']),p['tray_height']+1,p['tray_floor'])).clean()

def _hopper(p,coupon=False):
    d=_hopper_dims(p);body=_hopper_shape(p,d);gate=_gate_shape(p,d)
    gp=pose((0,d['gate_y'],p['gate_seat']),(90,0,0))
    if coupon:
        z0=p['gate_seat']-4.8;y0=d['guide_front_y']-p['guide_lip']-.5
        underbody=body.intersect(box(88,52,64,0,y=-62)).translate((0,88,0))
        vault_width=2*min(p['vault_half_width'],p['throat_width']/2+(p['reservoir_width']/2-p['wall']-p['throat_width']/2)*47/61)+12.8
        vault=body.intersect(box(vault_width,30,p['front_floor']+d['slope']*90+4,0,y=-5)).translate((0,20,0))
        body=body.intersect(box(68,17,34.8,z0,y=y0+8.5)).translate((0,-y0,-z0))
        gate=gate.intersect(box(p['gate_width']+1,40,p['gate_thickness']+2,-1,y=20))
        return [part('gate-track-section',body,'Actual hopper bottom stop and complete C-guide sections',design_class='coupon',coupon_for='gated-parts-hopper',critical_z_mm=[4.8,34.8]),
                part('gate-section',gate,'Production gate plate section for actual channel fit',
                     [pose((0,d['gate_y']-y0,4.8),(90,0,0))],design_class='coupon',critical_z_mm=[p['gate_thickness']]),
                part('underbody-section',underbody,'Actual print-orientation gable/front-guide/outrigger crop; not an assembly component',design_class='coupon',coupon_for='gated-parts-hopper',critical_z_mm=[p['base_floor'],p['front_support_height'],p['tunnel_apex'],p['gate_seat'],p['front_floor'],64]),
                part('vault-section',vault,'Actual centre underfloor vault in production orientation; sloping45-degree roof and retained feed floor',design_class='coupon',coupon_for='gated-parts-hopper',critical_z_mm=[p['base_floor'],60,75,90])] 
    return [part('hopper-body',body,'Gravity-assisted reservoir, inclined floor, manual slide gate guides and gabled undercut',
                 critical_z_mm=[p['base_floor'],p['front_support_height'],p['tunnel_apex'],p['gate_seat'],p['front_floor'],p['front_floor']+p['floor_rise']-p['vault_floor_ligament'],p['front_floor']+p['floor_rise'],p['height']],
                 colour='#6d7e85',loading_assumptions={'contents_g':p['assessment_contents_g'],'item_diameter_mm':p['assessment_item_diameter'],'scope':'Manual cold-parts batching; no hand pressure on feed floor, guaranteed gravity flow or metering;6.4mm vertical/5.4mm normal low-load floor minimum, substantial separate gate stop'}),
            part('slide-gate',gate,'Flat printed removable gate with solid bottom stop and exposed handhold',[gp],
                 critical_z_mm=[p['gate_thickness']],colour='#d19141',retention='Gravity closes against bottom stop; guides limit front/side movement; open position is hand held'),
            part('catch-tray',_tray_shape(p),'Removable receiving tray fitted beneath the outlet and gabled body',
                 [pose((0,0,p['base_floor']))],critical_z_mm=[p['tray_floor'],p['tray_height']],colour='#bb7846')]


def _easel_dims(p):
    require(p['plate_thickness']>=6 and p['receiver_thickness']>=10,'Easel plate and receiver thicknesses must be at least 6 and 10 mm')
    require(p['pocket_back']>=3.6 and p['pocket_depth']>=6,'Easel pocket back and engagement depth must be substantial')
    require(abs(p['pocket_back']+p['pocket_depth']-p['receiver_thickness'])<1e-8,'Receiver pocket depth/back do not close')
    require(.2<=p['fit_clearance']<=.6 and .2<=p['slot_clearance']<=.6,'Easel seat clearances must be 0.2–0.6 mm per side')
    require(p['base_floor']>=6 and p['rail_width']>=p['receiver_thickness']+2*p['fit_clearance']+6,'Easel rails must retain 3 mm socket walls and 6 mm base')
    require(p['tab_depth']>=10 and p['tab_length']>=30,'Receiver roots need substantial depth and contact length')
    require(p['panel_width']<=p['cradle_width']-8 and 0<p['panel_thickness']<=p['toe_height']-p['plate_thickness']-3,'Configured panel exceeds cradle or toe envelope')
    require(p['panel_height']<=180 and p['panel_mass_g']<=200,'This easel is scoped to light cold manual layout panels')
    require(p['angles']==[20,45,70] and p['default_angle'] in p['angles'],'Retained easel settings are 20,45,70 degrees')
    require(p['cradle_width']/2-(p['receiver_x']-p['receiver_thickness']/2)>=5.4,'Cradle lateral edge engagement is below 5.4 mm')
    body_z=p['base_floor']+p['tab_depth']
    return {'body_z':body_z,'left_x':-p['receiver_x']-p['receiver_thickness']/2,
            'right_x':p['receiver_x']+p['receiver_thickness']/2}

def _easel_pose(p,d,angle):
    i=p['angles'].index(angle);t=math.radians(angle);c=math.cos(t);s=math.sin(t)
    root_y=p['station_y'][i]-p['seat_length']*c
    root_z=p['receiver_height']-p['seat_length']*s
    return pose((0,root_y+p['slot_clearance']*s,d['body_z']+root_z-p['slot_clearance']*c),(angle,0,0))

def _receiver(p,mirror=False):
    w=p['receiver_length'];h=p['receiver_height'];th=p['receiver_thickness']
    body=box(w,h,th,0,y=h/2)
    for center in p['tab_centres']:
        body=body.fuse(box(p['tab_length'],p['tab_depth'],th,0,x=center,y=-p['tab_depth']/2))
    for angle,opening in zip(p['angles'],p['station_y']):
        t=math.radians(angle);c=math.cos(t);s=math.sin(t)
        root=(opening-p['seat_length']*c,h-p['seat_length']*s)
        uv=[(0,-p['slot_clearance']),(p['seat_length']+70,-p['slot_clearance']),
            (p['seat_length']+70,p['plate_thickness']+p['slot_clearance']),(0,p['plate_thickness']+p['slot_clearance'])]
        points=[(root[0]+u*c-v*s,root[1]+u*s+v*c) for u,v in uv]
        body=body.cut(prism(points,p['pocket_depth']+1,p['pocket_back']))
    if mirror:body=body.mirror('YZ')
    return body.clean()

def _easel_base(p,d):
    base=prism(clipped(p['base_width'],p['base_depth'],9),p['base_floor'])
    for side in [-1,1]:
        x=side*p['receiver_x'];rail=box(p['rail_width'],p['receiver_length'],p['tab_depth'],p['base_floor'],x)
        for y in p['tab_centres']:
            rail=rail.cut(box(p['receiver_thickness']+2*p['fit_clearance'],p['tab_length']+2*p['fit_clearance'],p['tab_depth']+1,p['base_floor'],x,y))
        base=base.fuse(rail)
    return base.clean()

def _cradle(p):
    body=box(p['cradle_width'],p['cradle_length'],p['plate_thickness'],0,y=p['cradle_length']/2)
    for side in [-1,1]:
        body=body.cut(box(p['window_width'],p['window_height'],p['plate_thickness']+2,-1,side*p['window_x'],p['window_y']))
    toe=box(p['cradle_width'],p['toe_depth'],p['toe_height']-p['plate_thickness'],p['plate_thickness'],y=p['toe_y']-p['toe_depth']/2)
    return body.fuse(toe).clean()

def _easel(p,coupon=False):
    d=_easel_dims(p);left=_receiver(p);cradle=_cradle(p)
    if coupon:
        xmin,xmax=-32,32;ymin,ymax=17,50
        fixed=left.intersect(box(xmax-xmin,ymax-ymin,p['receiver_thickness']+2,-1,x=(xmin+xmax)/2,y=(ymin+ymax)/2)).translate((-xmin,-ymin,0))
        root=cradle.intersect(box(12,32,p['plate_thickness'],0,x=-p['cradle_width']/2+6,y=16)).translate((p['cradle_width']/2-6,0,0))
        angle=45;t=math.radians(angle);c=math.cos(t);s=math.sin(t)
        xroot=-p['seat_length']*c;yroot=p['receiver_height']-p['seat_length']*s
        cp=pose((xroot-xmin+p['slot_clearance']*s,yroot-ymin-p['slot_clearance']*c,p['receiver_thickness']),(-90,-90,angle))
        return [part('angle-seat-section',fixed,'Actual middle45-degree blind receiver pocket; inspect in printed flat orientation',design_class='coupon',coupon_for='indexed-panel-easel',critical_z_mm=[p['pocket_back'],p['receiver_thickness']]),
                part('cradle-root-section',root,'Actual cradle edge/root strip for seating and withdrawal',[cp],design_class='coupon',critical_z_mm=[p['plate_thickness']])]
    angles={str(a):_easel_pose(p,d,a) for a in p['angles']}
    return [part('easel-foot',_easel_base(p,d),'Broad freestanding foot with two removable cheek receivers',critical_z_mm=[p['base_floor'],d['body_z']],colour='#687e83'),
            part('left-receiver',left,'Flat printed left cheek with three substantial blind indexed slots',
                 [pose((d['left_x'],0,d['body_z']),(90,0,90))],critical_z_mm=[p['pocket_back'],p['receiver_thickness']],colour='#a26643'),
            part('right-receiver',_receiver(p,True),'Mirrored right cheek; pockets face inward in assembly',
                 [pose((d['right_x'],0,d['body_z']),(90,0,-90))],critical_z_mm=[p['pocket_back'],p['receiver_thickness']],colour='#a26643'),
            part('panel-cradle',cradle,'Open structural support frame and positive lower toe for a measured light panel',
                 [angles[str(p['default_angle'])]],angle_poses=angles,critical_z_mm=[p['plate_thickness'],p['toe_height']],colour='#d19141',
                 loading_assumptions={'panel_width_mm':p['panel_width'],'panel_height_mm':p['panel_height'],'panel_thickness_mm':p['panel_thickness'],'panel_mass_g':p['panel_mass_g'],'scope':'Cold light manual layout or gentle finishing only; no clamping, machining or rated force'})]
