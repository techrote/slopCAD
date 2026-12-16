#!/usr/bin/env python3
"""Check actual STL sections and dimensions. Not a physical fit or slicer test."""
from pathlib import Path
from functools import reduce
import hashlib,json
import numpy as np
import trimesh
from shapely.geometry import Polygon, Point, box
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
R=Path(__file__).resolve().parent
T=15.4; seam=4.5; back=9.15; seat=10.85
pts=[(-40,-21),(-40,21),(39,-21),(39,21)]
buttons={'BOOT':(28.8,-18.6),'RESET':(33,-18.6),'RGB LED':(12.5,13)}
board=box(-40.5,-22.5,40.5,22.5).buffer(2.5,quad_segs=64)

def load(p):return trimesh.load(p,force='mesh')
def section(m,h,axis=2):
    normal=np.eye(3)[axis]; s=m.section(plane_normal=normal,plane_origin=normal*h)
    if s is None:return Polygon()
    assert s.is_closed,(h,axis,'open section')
    idx=[i for i in range(3) if i!=axis]
    return reduce(lambda a,b:a.symmetric_difference(b),[Polygon(p[:,idx]).buffer(0) for p in s.discrete],Polygon()).buffer(0)
def assembled(m):
    m=m.copy();m.apply_transform([[1,0,0,0],[0,-1,0,0],[0,0,-1,T],[0,0,0,1]]);return m

def draw(ax,g,color):
    for p in ([g] if g.geom_type=='Polygon' else getattr(g,'geoms',[])):
        if p.is_empty or p.geom_type!='Polygon':continue
        ax.fill(*p.exterior.xy,color=color,zorder=2)
        for r in p.interiors:ax.fill(*r.xy,color='white',zorder=3)

def diameter(m,h,xy,expected=None):
    s=m.section(plane_normal=[0,0,1],plane_origin=[0,0,h]);
    match=[p for p in s.discrete if np.allclose((p[:,:2].max(0)+p[:,:2].min(0))/2,xy,atol=.004)]
    if expected is not None:match=[p for p in match if np.allclose(np.ptp(p[:,:2],axis=0),[expected,expected],atol=.004)]
    assert len(match)==1,(xy,h,'bore not identified',len(match))
    return np.ptp(match[0][:,:2],axis=0).tolist()

report={'meshes':{},'variants':{},'limitations':['PCB corner radius 2.5 mm in simplified reference is an estimate; actual corner shape needs physical validation. R3 pocket fillet may interfere with sharper board corners. USB connector and cable overmold are not modeled: front-only 4.3 mm notch has to be physically tested. RGB LED target is photo-estimated, button centers apply owner correction but not confirmed. Button-hole web is 0.6 mm, check slicer; prior assumed 0.05 mm glass clearance retained.']}
assert not any(s in (R/'build.log').read_text() for s in ['ERROR:','WARNING:']), 'CAD export diagnostics'
for p in sorted(R.glob('*.stl')):
    m=load(p); assert m.is_watertight and m.is_winding_consistent and m.volume>0 and len(m.split(only_watertight=False))==1,p
    report['meshes'][p.name]={'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'triangles':len(m.faces),'bounds_mm':m.bounds.tolist(),'volume_mm3':m.volume,'solid_PLA_g':m.volume*.00124,'watertight':True,'single_solid':True,'winding_consistent':True}
assert len(report['meshes'])==6,report['meshes'].keys()
for v,length in [('N',90),('C',95.2)]:
    fm=load(R/f'CYD_H5{v}4_front.stl'); f=assembled(fm); b=load(R/f'CYD_H5{v}4_rear.stl')
    assert np.allclose(f.extents[:2],[length,55.8],atol=.001) and np.allclose(b.extents[:2],[length,55.8],atol=.001)
    assert abs(f.bounds[0,2]-seam)<.001 and abs(f.bounds[1,2]-T)<.001 and abs(b.bounds[1,2]-back)<.001
    zvals=np.unique(np.round(np.r_[f.vertices[:,2],b.vertices[:,2]],5)); zs=[(a+c)/2 for a,c in zip(zvals[:-1],zvals[1:]) if c-a>1e-4 and seam<(a+c)/2<back]
    zs+=list(np.arange(seam+.01,back,.19)); overlap=max(section(f,z).intersection(section(b,z)).area for z in zs)
    assert overlap<.0001,(v,'overlap',overlap)
    pcb_overlap=max(section(f,z).intersection(board).area for z in [9.16,9.5,10,10.5,10.74]); assert pcb_overlap<.0001,(v,'rounded board',pcb_overlap)
    # Unchanged nominal panel envelope (excludes flexible cables).
    for z in [10.76,10.86,11.5,12.5,13.39,13.41,14.2,14.34]:
        assert section(f,z).intersection(box(-30.5,-24.4,35.7,24.4)).area<.0001,(v,'glass',z)
    lo,hi=section(f,seat-.01),section(f,seat+.01)
    for x,y in pts:
        p=Point(x,y); ring=p.buffer(2.9,quad_segs=48).difference(p.buffer(1.7,quad_segs=48))
        assert lo.intersection(ring).area<.001 and hi.intersection(ring).area>ring.area-.01,(v,'land',x,y)
        r=p.buffer(2.5,quad_segs=48).difference(p.buffer(1.6,quad_segs=48)); assert section(b,back-.01).intersection(r).area>r.area-.01
        assert section(b,back+.01).intersection(r).area<.001
        assert np.allclose(diameter(f,12,(x,y)),[3.3,3.3],atol=.004)
        assert np.allclose(diameter(b,5,(x,y),2.6),[2.6,2.6],atol=.004)
        for z in [seat+.01,11,12,13,14,15.2]:assert section(f,z).intersection(p.buffer(1.64,quad_segs=48)).area<.001
        for z in [1,3,5,7,9]:assert section(b,z).intersection(p.buffer(1.29,quad_segs=48)).area<.001
    # Full-width pocket and no thin LCD-side rails.
    for z in [5,9,10.8,13.5,14]:
        assert section(f,z).intersection(box(-28,-25.249,30,25.249)).area<.0001
    # Actual internal rounded corner boundary at board plane: close to nominal R3 profile.
    outline=box(-40.2,-22.25,40.2,22.25).buffer(3,quad_segs=128)
    psec=section(f,10.0); clipped=psec.intersection(outline).area
    assert clipped<.12,(v,'cavity radius profile',clipped)
    # Actual aperture unchanged.
    paths=f.section(plane_normal=[0,0,1],plane_origin=[0,0,T-.5]).discrete
    match=[p for p in paths if 50<np.ptp(p[:,0])<65 and 40<np.ptp(p[:,1])<47]
    assert len(match)==1; p=match[0]; aperture=[p[:,0].min(),p[:,0].max(),p[:,1].min(),p[:,1].max()]
    assert np.allclose(aperture,[-28.15,31.85,-22.25,22.25],atol=.012)
    # USB front notch spans -4.2..8.2 Y, Z 4.5..8.8 only; rear short wall closed.
    frontyz=section(f,-44,axis=0); backyz=section(b,-44,axis=0)
    yz=frontyz.union(backyz); gap=box(-4.199,4.501,8.199,8.799)
    assert yz.intersection(gap).area<.0001
    for probe in [box(-4.4,4.6,-4.201,8.7),box(8.201,4.6,8.4,8.7),box(-4.1,8.801,8.1,9.0)]:assert frontyz.intersection(probe).area>probe.area-.002
    probe=box(-4.1,.05,8.1,4.49);assert backyz.intersection(probe).area>probe.area-.002,(v,'rear USB wall')
    # Direct rear button and LED viewing holes.
    for name,xy in buttons.items():
        d=4 if name=='RGB LED' else 3.6
        assert np.allclose(diameter(b,1,xy),[d,d],atol=.004),(v,name)
        for z in [.1,1,1.9]: assert section(b,z).intersection(Point(*xy).buffer(d/2-.01,quad_segs=48)).area<.001
    report['variants'][v]={'outer_mm':[length,55.8,T],'mounting_centres_xy_mm':pts,'front_land_height_from_exterior_mm':round(T-seat,2),'rear_support_plane_mm':back,'screen_aperture_bounds_xy_mm':aperture,'nominal_front_inner_corner_radius_mm':3,'nominal_pcb_corner_radius_tested_mm':2.5,'max_pcb_section_overlap_mm2':pcb_overlap,'max_sampled_shell_overlap_mm2':overlap,'assembly_section_samples':len(zs),'usb_yz_bounds_mm':[-4.2,4.5,8.2,8.8],'rear_usb_wall_closed':True,'button_and_LED_centres_mm':buttons,'front_mass_solid_PLA_g':fm.volume*.00124,'rear_mass_solid_PLA_g':b.volume*.00124,'total_mass_solid_PLA_g':(fm.volume+b.volume)*.00124}
    if v=='N':
        fig,axs=plt.subplots(2,2,figsize=(12,8),layout='constrained');fig.suptitle('CYD H5-N4 — checked STL sections',fontsize=17,fontweight='bold')
        ax=axs[0,0];draw(ax,section(f,12),'#537587');ax.set(title='Front mounting lands · Z = 12 mm',xlabel='USB ← X (mm) → Wi-Fi',ylabel='Y (mm)',xlim=(-46,46),ylim=(-29,29),aspect='equal')
        for x,y in pts:ax.plot(x,y,'+',color='#d87a31',markersize=8,zorder=4)
        ax=axs[0,1];draw(ax,psec,'#537587');ax.plot(*board.exterior.xy,ls='--',color='#d87a31',lw=1.7,zorder=5,label='Nominal PCB, R2.5 assumed');ax.set(xlim=(-45.8,-33),ylim=(16,28.8),aspect='equal',title='Front inner pocket · nominal R3',xlabel='X (mm)',ylabel='Y (mm)');ax.legend(loc='lower right',fontsize=8)
        ax=axs[1,0];draw(ax,frontyz,'#537587');draw(ax,backyz,'#8c9caa');ax.set(xlim=(-29,29),ylim=(-.5,16),aspect='equal',title='USB wall section · 12.4 × 4.3 mm',xlabel='Y (mm)',ylabel='Z (mm)');ax.plot([0,0],[0,T],ls=':',color='#d87a31',lw=1.3,zorder=5);ax.plot([-28,28],[seam,seam],ls='--',color='#25343b',lw=.8,zorder=5);ax.legend(handles=[Patch(color='#537587',label='Front'),Patch(color='#8c9caa',label='Rear')],loc='upper left',fontsize=8)
        ax=axs[1,1];draw(ax,section(b,1),'#537587');ax.set(xlim=(-46,46),ylim=(-29,29),aspect='equal',title='Rear · two Ø3.6 and one Ø4 mm hole',xlabel='USB ← X (mm) → Wi-Fi',ylabel='Y (mm)');
        for name,xy in buttons.items():
            dest={'BOOT':(18,-8),'RESET':(40,-6),'RGB LED':(12,3)}[name];ax.annotate(name,xy,xytext=dest,ha='center',fontsize=9,arrowprops=dict(arrowstyle='-',color='#d87a31'),zorder=6,color='#202b30')
        for ax in axs.flat:ax.grid(alpha=.16);ax.set_axisbelow(True)
        fig.savefig(R/'H5N4_sections.png',dpi=150,bbox_inches='tight');plt.close(fig)
(R/'validation.json').write_text(json.dumps(report,indent=2)+'\n'); print(json.dumps(report['variants'],indent=2));print('PASS:',len(report['meshes']),'STL files')
