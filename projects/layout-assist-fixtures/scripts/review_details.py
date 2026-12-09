#!/usr/bin/env python3
"""Reproducible actual STL sections and authenticated deposition enlargements.

Orange overlays are explicitly assumed external envelopes, never printable-part
renders or manufactured photographs. Teal section curves are exported STL.
"""
from __future__ import annotations
import hashlib,json,math,sys
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle,Circle
from matplotlib.collections import LineCollection
import numpy as np
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'tools'))
from fablib import load_mesh,require
from fab2lib import pose_matrix
from slice_fabrication3 import parse_gcode
FAMILY='layout-assist-fixtures'
OUT=ROOT/'build/industrial-fabrication-003/review'/FAMILY
SLICES=ROOT/'build/industrial-fabrication-003/slicing'
inputs={}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def bind(p):
    p=Path(p);inputs[str(p.relative_to(ROOT))]=sha(p);return p

def data(variant):
    folder=ROOT/'projects'/FAMILY/variant
    d=json.loads(bind(folder/'exports.json').read_text())
    require(json.loads(bind(folder/'family-validation.json').read_text())['status']=='PASS','Family receipt missing')
    meshes={}
    for row in d['parts']:
        f=bind(folder/row['stl']);require(sha(f)==row['stl_sha256'],'Mesh identity changed')
        meshes[row['name']]=load_mesh(f)
    return d,meshes

def transform(m,q):
    m=m.copy();m.apply_transform(pose_matrix(q));return m

def section(ax,m,origin,normal,axes=(0,2),label=None):
    sec=m.section(plane_origin=origin,plane_normal=normal)
    require(sec is not None,'Requested actual mesh section is empty')
    for i,loop in enumerate(sec.discrete):ax.plot(loop[:,axes[0]],loop[:,axes[1]],color='#176c78',linewidth=1.3,label=label if i==0 else None)

def style(ax,title,x,y):
    ax.set_title(title,fontsize=10);ax.set_xlabel(x+' / mm',fontsize=8);ax.set_ylabel(y+' / mm',fontsize=8)
    ax.set_aspect('equal');ax.tick_params(labelsize=8);ax.grid(alpha=.16);ax.set_facecolor('#f6f8f8')

def overlay(ax,xy,w,h,label=None):ax.add_patch(Rectangle(xy,w,h,facecolor='#c69234',edgecolor='#9e6c1e',alpha=.28,linewidth=.8,label=label))

def mechanism_sections():
    fig,axs=plt.subplots(2,2,figsize=(15,11),gridspec_kw={'height_ratios':[.52,1]});ax=axs[0,0]
    d,m=data('centre-finding-square');p=d['parameters'];rot={'rotate_xyz_deg':[0,0,-45],'translate_mm':[0,0,0]}
    head=transform(m['centre-head'],rot);cap=m['rule-clamp']
    q=next(r for r in d['parts'] if r['name']=='rule-clamp')['metadata']['assembly_poses'][0]
    cap=transform(transform(cap,q),rot)
    section(ax,head,[0,p['rule_width']/2,0],[0,1,0],label='Actual exported part section')
    section(ax,cap,[0,p['rule_width']/2,0],[0,1,0])
    overlay(ax,(p['rule_start_s'],-p['rule_thickness']),p['rule_length'],p['rule_thickness'],'Assumed measured rule')
    radius=20;chord=math.sqrt(radius**2-(p['rule_width']/2)**2);centre=radius*math.sqrt(2)
    overlay(ax,(centre-chord,0),2*chord,p['plate_thickness']+p['fence_height'],'40 mm stock envelope section')
    ax.axhline(0,color='#9c422c',linestyle='--',linewidth=.9);ax.set_xlim(-55,65);ax.set_ylim(-10,23)
    style(ax,'Centre finder: rule upper face and stock end share Z0','Bisector s','Z');ax.legend(fontsize=7,loc='upper left')
    ax=axs[0,1];d,m=data('beam-compass-heads');p=d['parameters']
    head=m['pivot-head'];cap=transform(m['beam-cap'],d['parts'][2]['metadata']['assembly_poses'][0])
    section(ax,head,[8,0,0],[1,0,0],axes=(1,2));section(ax,cap,[8,0,0],[1,0,0],axes=(1,2))
    overlay(ax,(-p['beam_width']/2,p['beam_floor']),p['beam_width'],p['beam_height'],'Assumed measured beam')
    ax.annotate(f"{p['clamp_gap']:.1f} mm cap gap",xy=(18,p['beam_floor']+p['beam_height']-.4),xytext=(9,25),arrowprops={'arrowstyle':'->'},fontsize=8)
    ax.set_xlim(-49,27);ax.set_ylim(-2,28);style(ax,'Beam head: cap bears on beam; sidewalls remain clear','Y','Z');ax.legend(fontsize=7,loc='upper left')
    ax=axs[1,0];d,m=data('twin-v-saddles');p=d['parameters'];section(ax,m['v-saddle'],[0,0,0],[0,1,0])
    for dia,color in zip(p['stock_diameters'],['#bca674','#a78543','#81611e']):
        r=dia/2;z=p['v_root_z']-p['v_root_width']/2+r*math.sqrt(2)
        ax.add_patch(Circle((0,z),r,fill=False,edgecolor=color,linewidth=1.1,label=f'Alternative stock D{dia:g}'))
    ax.set_xlim(-33,33);ax.set_ylim(-2,73);style(ax,'V saddle: separate cylindrical tangencies and a clear root','X','Z');ax.legend(fontsize=7,loc='upper left')
    ax=axs[1,1];d,m=data('depth-collar-setting-station');p=d['parameters'];x=p['depth']+p['sled_bolt_x']
    stop=transform(m['collar-stop'],d['parts'][1]['metadata']['assembly_poses'][0]);section(ax,m['station-base'],[x,0,0],[1,0,0],axes=(1,2));section(ax,stop,[x,0,0],[1,0,0],axes=(1,2))
    by=p['clamp_axis_y'];hz=p['base_floor']+p['sled_height'];r=p['tool_diameter']/2
    ax.add_patch(Circle((0,p['axis_height']),r,facecolor='#c69234',edgecolor='#9e6c1e',alpha=.28,label='Assumed tool section'))
    overlay(ax,(by-p['bolt_diameter']/2,hz-p['bolt_length']),p['bolt_diameter'],p['bolt_length'])
    overlay(ax,(by-p['bolt_head_diameter']/2,hz),p['bolt_head_diameter'],p['bolt_head_height'])
    roof=p['base_floor']-p['nut_channel_floor'];a=p['nut_af']/2;hole=p['bolt_diameter']/2
    overlay(ax,(by-a,roof-p['nut_thickness']),a-hole,p['nut_thickness']);overlay(ax,(by+hole,roof-p['nut_thickness']),a-hole,p['nut_thickness'])
    driver=Rectangle((by-5,hz+p['bolt_head_height']),10,25,fill=False,edgecolor='#a24d38',linestyle='--',label='Assumed driver envelope');ax.add_patch(driver)
    ax.set_xlim(-41,41);ax.set_ylim(-2,50);style(ax,'Station: off-axis driver and upward nut load against roof','Y','Z');ax.legend(fontsize=7,loc='upper left')
    fig.suptitle('Actual exported-mesh sections with explicitly assumed external interfaces\nTeal = STL section; orange = nonprinted measured-envelope assumptions',fontsize=13)
    fig.tight_layout(rect=(0,0,1,.95));out=OUT/'layout-mechanism-sections.png';fig.savefig(out,dpi=150);plt.close(fig);return out

def deposition_details():
    cases=[('centre-finding-square','rule-clamp',False,[6.0,6.24,6.48],None,True),
           ('interface-and-contact-coupons','side-clamp-pod',True,[7.2,9.36,9.6],(-5,13,-6,6),False),
           ('depth-collar-setting-station','station-base',True,[3.36,3.6,3.84],(50,74,10,26),False)]
    fig,axs=plt.subplots(3,3,figsize=(15,13));records=[]
    for row,(variant,name,mode,wanted,limits,local) in enumerate(cases):
        d,m=data(variant);mesh=m[name];offset=np.array([200,200])-(mesh.bounds[0,:2]+mesh.bounds[1,:2])/2
        slug=f'{FAMILY}--{variant}--{name}'+('--support-probe' if mode else '')
        g=bind(SLICES/(slug+'.gcode'));receipt=json.loads(bind(SLICES/(slug+'.json')).read_text())
        require(sha(g)==receipt['gcode_sha256'],'G-code hash changed')
        part=next(r for r in d['parts'] if r['name']==name);require(receipt['source_stl_sha256']==part['stl_sha256'],'Slice and mesh differ')
        reparsed,moves=parse_gcode(g);zs=sorted(set(round(float(v['end'][2]),4) for v in moves))
        # Include actual automatic-support deposition, not only neighbouring
        # object layers, in each supported interface's first enlargement.
        if mode:
            support_levels={}
            for v in moves:
                if 'support' in v['role'].lower():
                    zz=round(float(v['end'][2]),4);support_levels[zz]=support_levels.get(zz,0)+v['xy_length_mm']
            require(support_levels,'Expected support evidence is absent')
            wanted=[max(support_levels,key=support_levels.get),*wanted[1:]]
        selected=[]
        for col,target in enumerate(wanted):
            z=min(zs,key=lambda x:abs(x-target));i=zs.index(z);ax=axs[row,col]
            def xy(a):
                q=np.asarray(a)[:2]-offset
                if local:q=q@np.array([[math.sqrt(.5),-math.sqrt(.5)],[math.sqrt(.5),math.sqrt(.5)]])
                return q
            for old in ([zs[i-1]] if i else []):
                lines=[[xy(v['start']),xy(v['end'])] for v in moves if abs(v['end'][2]-old)<1e-4]
                ax.add_collection(LineCollection(lines,colors='#d1d7d9',linewidth=1.1))
            roles={}
            for v in moves:
                if abs(v['end'][2]-z)<1e-4:roles.setdefault(v['role'],[]).append([xy(v['start']),xy(v['end'])])
            for role,lines in roles.items():
                k=role.lower();color='#ba382c' if 'support' in k else '#ce8c21' if 'bridge' in k else '#176c78' if 'external' in k else '#537e86'
                ax.add_collection(LineCollection(lines,colors=color,linewidth=.8))
            if local:
                p=d['parameters'];ax.set_xlim(p['clamp_s']-17,p['clamp_s']+17);ax.set_ylim(-15,p['rule_width']+15)
            else:ax.set_xlim(*limits[:2]);ax.set_ylim(*limits[2:])
            ax.set_aspect('equal');ax.tick_params(labelsize=8);ax.set_facecolor('#f5f8f8');ax.set_title(f'{name} / actual Z{z:.2f} mm',fontsize=10)
            ax.set_xlabel('s / mm' if local else 'X / mm',fontsize=8);ax.set_ylabel('t / mm' if local else 'Y / mm',fontsize=8);selected.append(z)
        records.append({'variant':variant,'part':name,'supports_enabled':mode,'actual_layers_mm':selected,'gcode_sha256':sha(g),'stl_sha256':part['stl_sha256']})
    fig.suptitle('Authenticated deposition enlargements\nGrey = prior layer; teal = material; amber = bridge role; red = automatic support',fontsize=13)
    fig.tight_layout(rect=(0,0,1,.94));out=OUT/'layout-critical-feature-enlargements.png';fig.savefig(out,dpi=150);plt.close(fig);return out,records

def main():
    OUT.mkdir(parents=True,exist_ok=True);bind(__file__);bind(ROOT/'tools/slice_fabrication3.py');bind(ROOT/'tools/fablib.py');bind(ROOT/'tools/fab2lib.py')
    a=mechanism_sections();b,records=deposition_details()
    centre_dir=ROOT/'projects'/FAMILY/'centre-finding-square'
    centre_receipt=json.loads(bind(centre_dir/'family-validation.json').read_text())
    cp=json.loads(bind(centre_dir/'params.json').read_text())
    contact=centre_receipt['functional_checks']['cap_to_rule_bearing'];pressure=np.array(contact['press_direction'])
    aligned=sum(row['area_mm2'] for row in contact['planar_contact_patches'] if np.dot(row['normal_from_fixed'],pressure)<-.999999)
    require(abs(aligned-cp['cap_length']*cp['rule_width'])<.02,'Side datum contact must not substitute for the full cap compression patch')
    result={'status':'ACTUAL_GEOMETRY_AND_DEPOSITION_DETAILS','centre_compression_face_area_mm2':aligned,'family':FAMILY,'inputs_sha256':inputs,
            'outputs_sha256':{f.name:sha(f) for f in [a,b]},'magnified_actual_layers':records,
            'scope':'Actual STL section curves and authenticated slice paths, with clearly labelled external assumed envelopes. No photographs, physical fits, calibrated accuracy, strength or support-removal success are claimed.'}
    (OUT/'layout-detail-evidence.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'status':result['status'],'images':[a.name,b.name]}))
if __name__=='__main__':main()
