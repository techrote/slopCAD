#!/usr/bin/env python3
"""Reproduce actual hopper development sections and the three actual easel poses."""
from pathlib import Path
import importlib.util
import hashlib
import json
import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import numpy as np

FAMILY=Path(__file__).resolve().parents[1]
ROOT=FAMILY.parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from fablib import load_mesh,sha256,write_json
from fab2lib import pose_matrix
spec=importlib.util.spec_from_file_location('finishing_independent_sections',FAMILY/'verify.py')
verify=importlib.util.module_from_spec(spec);spec.loader.exec_module(verify)
OUT=ROOT/'build/industrial-fabrication-003/review/finishing-bench-systems'
OUT.mkdir(parents=True,exist_ok=True)

before=FAMILY/'development/hopper-before-outriggers.stl'
after=FAMILY/'gated-parts-hopper/hopper-body.stl'
meshes=[load_mesh(before),load_mesh(after)]
fig,axes=plt.subplots(2,2,figsize=(14,10))
for col,(m,label) in enumerate(zip(meshes,['Rejected constant-gable candidate','Retained tapered broad vault'])):
    for row,(axis,coord,axlabels) in enumerate([(0,0,('Y / mm','Z / mm')),(1,35,('X / mm','Z / mm'))]):
        ax=axes[row,col]
        for q in verify.section(m,coord,axis):
            xy=np.asarray(q.exterior.coords);ax.fill(xy[:,0],xy[:,1],color='#7d9298' if col else '#aa8c80')
            for hole in q.interiors:
                xy=np.asarray(hole.coords);ax.fill(xy[:,0],xy[:,1],color='#f6f8f7')
        ax.set_aspect('equal');ax.set_facecolor('#f6f8f7');ax.set_xlabel(axlabels[0]);ax.set_ylabel(axlabels[1])
        ax.set_title(label+'\nActual STL section: '+'XYZ'[axis]+f'={coord:g} mm',fontsize=11)
fig.suptitle('Hopper material redesign — real exported geometry\nSolid shading is sectioned CAD material; it does not represent printed infill.',fontsize=14)
fig.tight_layout(rect=(0,0,1,.94));fig.savefig(OUT/'hopper-development-sections.png',dpi=150);plt.close(fig)

manifest_path=FAMILY/'indexed-panel-easel/exports.json';manifest=json.loads(manifest_path.read_text())
parts={p['name']:p for p in manifest['parts']};angles=[20,45,70]
fig=plt.figure(figsize=(18,7));colors=['#71858b','#b17b56','#b17b56','#ce9953']
scene_rows=[]
for panel,angle in enumerate(angles):
    ax=fig.add_subplot(1,3,panel+1,projection='3d');points=[];transforms={}
    for (name,p),color in zip(parts.items(),colors):
        where=p['metadata']['angle_poses'][str(angle)] if name=='panel-cradle' else p['metadata']['assembly_poses'][0]
        m=load_mesh(FAMILY/'indexed-panel-easel'/p['stl']);m.apply_transform(pose_matrix(where));points.append(m.vertices)
        ax.add_collection3d(Poly3DCollection(m.triangles,facecolors=color,edgecolors='#35454b',linewidths=.15,alpha=1))
        transforms[name]=where
    xyz=np.vstack(points);low=xyz.min(0);high=xyz.max(0);middle=(low+high)/2;span=max(high-low)
    ax.set_xlim(middle[0]-span/2,middle[0]+span/2);ax.set_ylim(middle[1]-span/2,middle[1]+span/2);ax.set_zlim(0,span)
    ax.set_box_aspect([1,1,1]);ax.view_init(elev=26,azim=-58);ax.set_axis_off();ax.set_title(f'{angle}° setting — same four parts',fontsize=13)
    scene_rows.append({'angle_deg':angle,'poses':transforms,'scene_extents_mm':(high-low).tolist()})
fig.suptitle('Indexed panel easel — all retained configurations\nActual exported STL at the exact recorded validation poses; no panel or manufactured photograph.',fontsize=14)
fig.tight_layout(rect=(0,0,1,.9));fig.savefig(OUT/'easel-settings.png',dpi=150);plt.close(fig)
# Compare real, same-profile support-probe receipts. Earlier G-code identities
# are recorded by their retained receipts; only current G-code is regenerated.
comparison=[]
archive=[('Initial constant gable','hopper-before-outriggers-slice.json','hopper-before-outriggers.stl','before-front-outriggers.py','hopper-before-outriggers-params.json'),
         ('Three narrow vaults','three-vaults-support-probe.json','three-vaults-body.stl','three-vaults-source.py','three-vaults-params.json'),
         ('Broad rectangular gable','broad-rectangular-support-probe.json','broad-rectangular-body.stl','broad-rectangular-source.py','broad-rectangular-params.json'),
         ('Tapered shell before final roots','tapered-before-transition-support-probe.json','tapered-before-transition-body.stl','tapered-before-transition-source.py','tapered-before-transition-params.json')]
profile=ROOT/'tools/slicer-evaluation-06.ini';profile_hash=sha256(profile)
for label,receipt,mesh,source,params in archive:
    directory=FAMILY/'development';d=json.loads((directory/receipt).read_text())
    assert d['source_stl_sha256']==sha256(directory/mesh),'Archived slice/mesh mismatch'
    assert d['profile_sha256']==profile_hash and d['supports_enabled'],'Different comparison profile or support mode'
    comparison.append({'label':label,'filament_g':float(d['slicer_filament_used_g']),
        'time':d['slicer_estimated_time'],'support_path_mm':d['support_deposited_path_length_mm'],
        'recorded_gcode_sha256':d['gcode_sha256'],'slicer_version':d['slicer_version'],
        'tracked_inputs_sha256':{str((directory/n).relative_to(ROOT)):sha256(directory/n) for n in [receipt,mesh,source,params]}})
current=ROOT/'build/industrial-fabrication-003/slicing/finishing-bench-systems--gated-parts-hopper--hopper-body--support-probe.json'
d=json.loads(current.read_text());assert d['source_stl_sha256']==sha256(after),'Current slice/mesh mismatch'
assert d['profile_sha256']==profile_hash and d['supports_enabled'],'Different retained comparison profile'
comparison.append({'label':'Retained tapered hopper','filament_g':float(d['slicer_filament_used_g']),
    'time':d['slicer_estimated_time'],'support_path_mm':d['support_deposited_path_length_mm'],
    'recorded_gcode_sha256':d['gcode_sha256'],'slicer_version':d['slicer_version'],
    'current_inputs_sha256':{str(q.relative_to(ROOT)):sha256(q) for q in [current,after,FAMILY/'model.py',FAMILY/'gated-parts-hopper/params.json']}})
material={'profile_sha256':profile_hash,'support_probe_enabled_for_every_row':True,'rows':comparison,
    'initial_to_retained_reduction_percent':100*(comparison[0]['filament_g']-comparison[-1]['filament_g'])/comparison[0]['filament_g'],
    'scope':'Actual generic-profile slicer estimates, including generated support. Earlier G-code identities are retained receipts; the models/source/parameters permit rerunning. Not weighed printed parts.'}
write_json(OUT/'hopper-material-comparison.json',material)
images=['hopper-development-sections.png','easel-settings.png']
write_json(OUT/'finishing-review.json',{'status':'RENDERED_FROM_EXPORTED_GEOMETRY','script_sha256':sha256(__file__),
    'helper_sources_sha256':{str(q.relative_to(ROOT)):sha256(q) for q in [FAMILY/'verify.py',ROOT/'tools/fablib.py',ROOT/'tools/fab2lib.py',ROOT/'tools/fab3lib.py']},
    'reproduce':'.venv3/bin/python projects/finishing-bench-systems/scripts/review.py',
    'source_mesh_sha256':{str(p.relative_to(ROOT)):sha256(p) for p in [before,after,*[FAMILY/'indexed-panel-easel'/p['stl'] for p in parts.values()]]},
    'material_comparison':material,'material_comparison_json_sha256':sha256(OUT/'hopper-material-comparison.json'),
    'easel_exports_sha256':sha256(manifest_path),'retained_easel_settings':scene_rows,
    'images':{n:sha256(OUT/n) for n in images},'scope':'Actual geometry and recorded assembly transforms; not printed fit, stiffness, flow or load qualification.'})
print('Rendered',*images)
