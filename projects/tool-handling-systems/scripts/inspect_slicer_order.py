#!/usr/bin/env python3
"""Inspect a fixed hosted ordered-path mismatch without changing any gate."""
from __future__ import annotations
import argparse, collections, difflib, gzip, hashlib, importlib.util, json, math, sys, tempfile
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
import numpy as np

ROOT=Path(__file__).resolve().parents[3]
ARCHIVE=ROOT/'projects/tool-handling-systems/development/slicer-order-run3'
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--output',type=Path,default=ROOT/'build/industrial-fabrication-003/review/tool-handling-systems/slicer-order-investigation')
args=parser.parse_args();OUT=args.output.resolve();OUT.mkdir(parents=True,exist_ok=True)
SOURCE_RECORD_PATH=ARCHIVE/'source-record.json'
SOURCE_RECORD=json.loads(SOURCE_RECORD_PATH.read_text())
TEMP=tempfile.TemporaryDirectory(prefix='slopcad-slicer-order-')
RAW=[];COMPRESSED=[]
for filename in ('local-reviewed.gcode.gz','hosted-run3-rejected.gcode.gz'):
    compressed=ARCHIVE/filename;blob=compressed.read_bytes();raw=gzip.decompress(blob)
    expected=SOURCE_RECORD['fixtures'][filename]
    assert hashlib.sha256(blob).hexdigest()==expected['compressed_sha256'],'Compressed investigation fixture changed'
    assert hashlib.sha256(raw).hexdigest()==expected['raw_sha256'],'Original G-code identity changed'
    target=Path(TEMP.name)/filename[:-3];target.write_bytes(raw);RAW.append(target);COMPRESSED.append(compressed)
LOCAL,HOSTED=RAW
IDENTITY_SOURCE=ROOT/'projects/tool-handling-systems/scripts/reproduce_review_evidence.py'
spec=importlib.util.spec_from_file_location('review_identity',IDENTITY_SOURCE)
identity=importlib.util.module_from_spec(spec);spec.loader.exec_module(identity)

def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def rel(p):return str(Path(p).relative_to(ROOT))
def token(m):
    vals=[*m['start'],*m['end'],m['extrusion_mm'],m['width_mm']]
    return tuple(0. if abs(float(x))<.0000005 else round(float(x),6) for x in vals)+(m['role'],)
def token_sha(tokens):
    return hashlib.sha256(json.dumps(tokens,separators=(',',':')).encode()).hexdigest()
def layers(moves):
    result=collections.defaultdict(list)
    for m in moves:result[round(float(m['end'][2]),4)].append(m)
    return dict(result)
def raw_layers(p):
    result={};z=None
    for line in p.read_text().splitlines():
        if line.startswith(';Z:'):z=float(line[3:]);result[z]=[]
        if z is not None:result[z].append(line)
    return result
def actual_travel(p):
    xyz=np.zeros(3);e=0.;relative_e=False;relative_xyz=False;feed=0.;z=None;result=collections.defaultdict(list)
    for raw in p.read_text().splitlines():
        if raw.startswith(';Z:'):z=float(raw[3:])
        line=raw.split(';',1)[0].strip()
        if not line:continue
        words=line.split();cmd=words[0];vals={}
        for word in words[1:]:
            try:vals[word[0]]=float(word[1:])
            except (ValueError,IndexError):pass
        if 'F' in vals:feed=vals['F']
        if cmd=='M82':relative_e=False
        elif cmd=='M83':relative_e=True
        elif cmd=='G90':relative_xyz=False
        elif cmd=='G91':relative_xyz=True
        elif cmd=='G92':
            if 'E' in vals:e=vals['E']
            for k,n in enumerate('XYZ'):
                if n in vals:xyz[k]=vals[n]
        elif cmd in ('G0','G1'):
            nxt=xyz.copy()
            for k,n in enumerate('XYZ'):
                if n in vals:nxt[k]=xyz[k]+vals[n] if relative_xyz else vals[n]
            de=vals.get('E',0) if relative_e else vals.get('E',e)-e
            if 'E' in vals:e=e+vals['E'] if relative_e else vals['E']
            distance=float(np.linalg.norm(nxt[:2]-xyz[:2]))
            if z is not None and de<=1e-7 and distance>1e-6:
                result[z].append({'start':xyz.tolist(),'end':nxt.tolist(),'e_delta':round(float(de),6),'feed_mm_min':feed,'xy_length_mm':distance})
            xyz=nxt
    return dict(result)

stats=[];moves=[]
for p in (LOCAL,HOSTED):
    s,m=identity.parse_gcode(p);stats.append(s);moves.append(m)
assert identity.deposition_identity(moves[0])==SOURCE_RECORD['local_deposited_path_sha256'],'Original reviewed ordered identity changed'
assert identity.deposition_identity(moves[1])==SOURCE_RECORD['rejected_hosted_deposited_path_sha256'],'Rejected hosted ordered identity changed'
ll,hl=map(layers,moves)
assert set(ll)==set(hl)
changed=[z for z in sorted(ll) if [token(m) for m in ll[z]]!=[token(m) for m in hl[z]]]
assert changed==[63.6,66.24,85.92,86.4]
assert all(collections.Counter(map(token,ll[z]))==collections.Counter(map(token,hl[z])) for z in ll)
travel=[actual_travel(p) for p in (LOCAL,HOSTED)]
travel_changed=[z for z in sorted(set(travel[0])|set(travel[1])) if travel[0].get(z)!=travel[1].get(z)]
raw=[raw_layers(p) for p in (LOCAL,HOSTED)]
diff=[];layer_records=[]
fig,axes=plt.subplots(4,2,figsize=(15,13.5))
for row,z in enumerate(changed):
    a,b=list(map(token,ll[z])),list(map(token,hl[z]))
    assert b==a[-15:]+a[:-15]
    small=set(a[-15:]);block=[m for m in ll[z] if token(m) in small]
    points=np.asarray([p for m in block for p in (m['start'][:2],m['end'][:2])])
    layer_records.append({'z_mm':z,'deposited_moves':len(a),'reordered_block_moves':15,
        'local_block_indices_zero_based':[len(a)-15,len(a)],'hosted_block_indices_zero_based':[0,15],
        'same_multiset_of_directed_segments_extrusion_width_and_role':True,
        'local_order_sha256':identity.deposition_identity(ll[z]),'hosted_order_sha256':identity.deposition_identity(hl[z]),
        'moved_block_tokens':a[-15:],'moved_block_xy_bounds_mm':[points.min(0).tolist(),points.max(0).tolist()],
        'local_travel_xy_mm':sum(m['xy_length_mm'] for m in travel[0][z]),
        'hosted_travel_xy_mm':sum(m['xy_length_mm'] for m in travel[1][z]),
        'local_order':'Main shell then small exterior rim island','hosted_order':'Small exterior rim island then main shell'})
    diff.extend(difflib.unified_diff(raw[0][z],raw[1][z],fromfile=f'local/Z{z}',tofile=f'hosted-run3/Z{z}',lineterm=''))
    for col,(name,layer) in enumerate((('Local reviewed',ll[z]),('Hosted run 3',hl[z]))):
        ax=axes[row,col]
        t=travel[col][z]
        ax.add_collection(LineCollection([[m['start'][:2],m['end'][:2]] for m in t],colors='#b14742',linewidths=.7,linestyles='dashed',alpha=.7))
        for is_small,color in ((False,'#176c78'),(True,'#c58926')):
            selected=[m for m in layer if (token(m) in small)==is_small]
            ax.add_collection(LineCollection([[m['start'][:2],m['end'][:2]] for m in selected],colors=color,linewidths=1.2))
        first=layer[0]['start'];last=layer[-1]['end']
        ax.scatter([first[0]],[first[1]],s=30,c='#174c33',marker='o',zorder=6,label='First deposited segment starts')
        ax.scatter([last[0]],[last[1]],s=35,c='#7e2742',marker='x',zorder=6,label='Last deposited segment ends')
        main_order,small_order=(1,2) if col==0 else (2,1)
        ax.text(192,200,f'{main_order}: main shell',ha='center',va='center',fontsize=10,color='#176c78',bbox={'facecolor':'white','edgecolor':'none','alpha':.85})
        ax.annotate(f'{small_order}: rim island',xy=(219.4,200),xytext=(208,211),fontsize=9,color='#926117',arrowprops={'arrowstyle':'->','color':'#926117'})
        ax.set_xlim(175,224);ax.set_ylim(187,214);ax.set_aspect('equal');ax.set_facecolor('#f4f7f8')
        ax.set_title(f'{name} / deposited Z = {z:.2f} mm',fontsize=11)
        ax.set_xlabel('Slicer X / mm',fontsize=8);ax.set_ylabel('Slicer Y / mm',fontsize=8);ax.tick_params(labelsize=8)
fig.suptitle('Guard extension: four exact island-order differences\nSame directed deposited segments, extrusion deltas, widths and roles. Red dashed = actual non-extruding XY motion; green dot = first start; purple cross = final end.',fontsize=12)
fig.tight_layout(rect=(0,0,1,.95),h_pad=2.5,w_pad=2.5)
picture=OUT/'guard-extension-island-order-comparison.png';fig.savefig(picture,dpi=160);plt.close(fig)
diff_path=OUT/'guard-extension-four-layers.diff';diff_path.write_text('\n'.join(diff)+'\n')
fields=[k for k in stats[0] if stats[0][k]!=stats[1][k]]
probe_summary=SOURCE_RECORD['threads1_probe']
result={'status':'EXACT_FOUR_LAYER_ORDER_ONLY_DEPOSITION_DIFFERENCE','source_commit':'0cb3888caace9a1ba2c8641ebbdb1056302e646e',
    'hosted_artifact_id':16264953820,'hosted_artifact_zip_sha256':SOURCE_RECORD['hosted_artifact_zip_sha256'],
    'identity_schema':identity.IDENTITY_SCHEMA,'identity_scope':identity.IDENTITY_SCOPE,
    'new_visual_review_performed':False,'new_slicer_probes_performed':False,'inputs':{rel(p):sha(p) for p in (*COMPRESSED,SOURCE_RECORD_PATH,IDENTITY_SOURCE,ROOT/'tools/slice_fabrication3.py')},'raw_fixture_sha256':{'local':sha(LOCAL),'hosted':sha(HOSTED)},
    'local_deposited_path_sha256':identity.deposition_identity(moves[0]),'hosted_deposited_path_sha256':identity.deposition_identity(moves[1]),
    'deposited_layers':len(ll),'deposited_moves':len(moves[0]),'unchanged_ordered_layers':len(ll)-len(changed),
    'all_layers_have_identical_segment_multisets_at_declared_precision':True,'changed_layers':layer_records,
    'travel_changed_layer_z_mm':travel_changed,'changed_slice_summary_fields':{k:[stats[0][k],stats[1][k]] for k in fields},
    'base_first_layer_identical':identity.deposition_identity(ll[min(ll)])==identity.deposition_identity(hl[min(hl)]),
    'bridge_role_ordered_segments_identical':identity.deposition_identity([m for m in moves[0] if 'bridge' in m['role'].lower()])==identity.deposition_identity([m for m in moves[1] if 'bridge' in m['role'].lower()]),
    'outputs_sha256':{p.name:sha(p) for p in (picture,diff_path)},'script_sha256':sha(__file__),
    'threads1_probe':probe_summary,'threads2_probe':SOURCE_RECORD['threads2_probe'],
    'scope':'Reproduction of the retained historical investigation; no new visual inspection or slicer trial is performed. This comparison does not approve an alternate identity or change the gate. Island order and actual travel differ, so no machine-command, timing, cooling or physical-process equivalence is claimed. Geometry and material-path equality are finite digital observations. All models remain unprinted.'}
(OUT/'guard-extension-order-comparison.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'status':result['status'],'changed_layers':changed,'travel_changed_layers':travel_changed,'deposited_moves':result['deposited_moves'],'probe_matches':[p['matches_local'] for p in result['threads1_probe']['probes']],'image':rel(picture)}),flush=True)

TEMP.cleanup()
