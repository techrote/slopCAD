"""Write measured-envelope example presets; not manufacturer dimensions.

Run only deliberately: this resets the editable JSON presets to the examples.
"""
import copy,json
from pathlib import Path
ROOT=Path(__file__).parent
spanner={"floor_mm":4,"cheek_mm":3.2,"frame_rail_mm":6,"lane_pitch_mm":42,
    "end_margin_mm":6,"minimum_finger_gap_mm":8,"support_span_fraction":0.42,
    "land_depth_mm":8,"waist_clearance_mm":0.6,"cheek_height_mm":3.2,"finger_window_width_mm":24,
    "spanners":[{"length_mm":L,"head_width_mm":H,"head_length_mm":HL,"waist_width_mm":W,
        "thickness_mm":T,"seat_z_mm":Z,"assumed_mass_g":M} for L,H,HL,W,T,Z,M in
        [(120,18,22,8,4,10,50),(140,22,24,9,4.5,12,70),(160,26,26,11,5,14,90),
         (180,30,28,12,5.5,16,120),(200,34,30,14,6,18,150)]]}
suspension={"floor_mm":6,"fit_clearance_mm":0.35,"upright_thickness_mm":8,"bridge_mm":6.4,
    "root_width_mm":26,"root_depth_mm":14,"shoulder_width_mm":42,"upper_shoulder_mm":28,
    "tongue_width_mm":16,"upper_seat_y_mm":126,"upright_length_mm":140,
    "base_width_mm":224,"base_depth_mm":100,"base_window_width_mm":100,"base_window_depth_mm":52,
    "receiver_wall_mm":6,"upright_x_mm":86,"bridge_width_mm":210,"bridge_depth_mm":36,
    "driver_pitch_mm":50,"stem_total_clearance_mm":0.8,"minimum_handle_gap_mm":8,
    "minimum_tip_gap_mm":10,"drivers":[{"stem_diameter_mm":D,"handle_length_mm":L,
      "handle_diameter_mm":14,"stem_length_mm":S,"assumed_mass_g":100}
       for D,L,S in [(6,38,100),(8,40,110),(10,42,115)]]}
carousel={"base_floor_mm":6,"bearing_rise_mm":2,"spindle_top_mm":22,"rotor_mm":6,
    "spindle_diameter_mm":16,"spindle_radial_clearance_mm":0.3,"bearing_outer_diameter_mm":80,
    "bearing_inner_diameter_mm":36,"nut_af_mm":7.3,"nut_depth_mm":3.5,"bolt_hole_mm":4.4,
    "hub_height_mm":12,"hub_diameter_mm":28,"minimum_axial_float_mm":1,
    "base_diameter_mm":148,"rotor_diameter_mm":140,"seat_radius_mm":48,
    "stem_total_clearance_mm":0.6,"seat_edge_mm":2,"pod_top_mm":16,"pocket_floor_mm":4,
    "cap_diameter_mm":32,"cap_mm":4,"finger_scallop_diameter_mm":16,"minimum_collet_gap_mm":8,
    "hardware":{"screw_shank_diameter_mm":4,"screw_underhead_length_mm":25,
      "screw_head_diameter_mm":8,"screw_head_height_mm":4,"nut_af_mm":7,"nut_height_mm":3.2},
    "collets":[{"stem_diameter_mm":D,"stem_length_mm":8,"flange_diameter_mm":D+8,
      "flange_thickness_mm":4,"body_diameter_mm":D+10,"body_height_mm":24,
      "assumed_mass_g":50} for D in [12,14,16,18,20]]}
guard={"blade_width_mm":18,"blade_thickness_mm":6,"blade_length_mm":180,"blade_clearance_mm":2,
    "wall_mm":3.2,"key_spine_mm":14,"fit_clearance_mm":0.35,"outer_floor_mm":6,
    "outer_height_mm":126,"foot_width_mm":80,"foot_depth_mm":60,"foot_mm":4,
    "extension_length_mm":122,"collar_mm":4,"collar_overhang_mm":4,
    "extension_heights_mm":[170,190,210],"selected_extension_index":2,"key_from_top_mm":25,
    "key_height_mm":6,"key_width_mm":6,"key_side_clearance_mm":0.4,"key_vertical_clearance_mm":0.8,
    "key_end_allowance_mm":2,"key_head_width_mm":14,"key_head_depth_mm":6,
    "minimum_overlap_mm":32,"minimum_tip_gap_mm":10,"handle_bearing_width_mm":32,
    "handle_bearing_depth_mm":16,"handle_shoulder_height_mm":8,"handle_height_mm":70,
    "handle_diameter_mm":28,"assumed_tool_mass_g":180}
PRESETS={"graduated-spanner-gallery":spanner,"t-handle-suspension-dock":suspension,
    "turntable-collet-carousel":carousel,"indexed-file-guard":guard,
    "mechanism-fit-coupons":{"carousel":copy.deepcopy(carousel),"suspension":copy.deepcopy(suspension),"guard":copy.deepcopy(guard)}}
if __name__=="__main__":
    for name,p in PRESETS.items():
        out=ROOT/name;out.mkdir(exist_ok=True)
        (out/"params.json").write_text(json.dumps(p,indent=2)+"\n")
