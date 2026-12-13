/* CYD three-bolt cases v0.2 — C (continuous) / D (lobed).
   Nominal ESP32-2432S028R CYD2USB; all dimensions in mm.
   Assembly coordinates: rear outside Z=0, screen face Z=T.
   USB short edge -X. Two bolts on +Y, one on -Y, all outside PCB.
   Front export flipped face-down; rear export flat-down.
   e.g. openscad -o C_front.stl -D 'design="C"' -D 'part="front"' CYD_three_bolt.scad
*/
design="C"; // [C,D]
part="assembly"; // [assembly,exploded,front,rear,collision,usb_front,usb_rear,nut_coupon]
show_board=true;
show_hardware=true;
// Carried over from previous case. Physical measurement still required.
pcb_x=86; pcb_y=50; pcb_t=1.6;
hole_x=78; hole_y=42;
screen_x=59.8; screen_y=44.5; screen_cx=2.6; screen_cy=0;
screen_top=5.2; // measured from PCB backside (nominal)
usb_y=2.5; usb_z=-1.55; usb_w=14.4; usb_h=8.4;
locating_pins=false; pin_d=2.2;
board_gap=.55; clamp_gap=.15;
face_t=2; floor_t=2;
// Hardware fit: tune these values using nut coupon first.
M4_nut_af=7.05; M5_nut_af=8.05;
M4_nut_depth=3.55; M5_nut_depth=4.35;
$fn=48; E=.04;
C=design=="C";
W=C?92.8:94;
base_H=C?71.4:57.6;
T=C?18.4:20.4;
back_z=T-2.3-screen_top;
front_z=back_z+pcb_t;
face_in=T-face_t;
seam=C?8.2:10.2;
wall=C?2.5:2.65;
corner=C?4:3;
edge_bevel=.45;
bolt_x=C?34:34;
bolt_y=C?29.9:31.0;
bolt_pts=[[-bolt_x,bolt_y],[bolt_x,bolt_y],[0,-bolt_y]];
boss_r=C?5.2:6.0;
lobe_r=7.1;
bolt_clear=C?4.5:5.5;
bolt_len=C?18:20;
head_d=C?7:8.5;
head_h=C?4:5;
nut_af=C?M4_nut_af:M5_nut_af;
nut_depth=C?M4_nut_depth:M5_nut_depth;
lip_h=1.45; lip_gap=.25; recess_extra=1.05;

module roundrect(w,h,r){offset(r=r) square([w-2*r,h-2*r],center=true);}
module core(){
  if(C) roundrect(W,base_H,corner);
  else polygon([[-W/2+corner,-base_H/2],[W/2-corner,-base_H/2],[W/2,-base_H/2+corner],[W/2,base_H/2-corner],[W/2-corner,base_H/2],[-W/2+corner,base_H/2],[-W/2,base_H/2-corner],[-W/2,-base_H/2+corner]]);
}
module outer2d(){
  if(C) core();
  else offset(r=-1.05) offset(r=1.05) union(){ // round the re-entrant lobe junctions
    core();
    for(p=bolt_pts) hull(){translate(p) circle(r=lobe_r);translate([p[0],sign(p[1])*(base_H/2-3.4)]) circle(r=lobe_r);}
  }
}
module profile(inset=0){if(inset==0) outer2d();else offset(delta=-inset) outer2d();}
module slab(z0,z1,inset=0){translate([0,0,z0]) linear_extrude(height=z1-z0) profile(inset);}
// Use thin cross-sections with scaling-free offset; hull only convex C profile.
// For D use a stepped edge relief, retaining concave lobe topology.
module shell_outer(z0,z1,front=false){
  if(C){
    if(front){slab(z0,z1-edge_bevel+E);hull(){slab(z1-edge_bevel,z1-edge_bevel+E);slab(z1-E,z1,edge_bevel);}}
    else {hull(){slab(z0,z0+E,edge_bevel);slab(z0+edge_bevel-E,z0+edge_bevel);}slab(z0+edge_bevel-E,z1);}
  } else slab(z0,z1); // planar faces, intentional square edges on lobed variant
}
module boss2d(extra=0){
  for(p=bolt_pts) intersection(){
    translate(p) circle(r=boss_r+extra);
    // No post intrudes into the PCB envelope (including lateral fit gap).
    translate([-W, p[1]>0?pcb_y/2+board_gap-extra:-W])
      square([2*W,p[1]>0?W:W-pcb_y/2-board_gap+extra]);
  }
}
module bosses(z0,z1,extra=0){translate([0,0,z0]) linear_extrude(height=z1-z0) boss2d(extra);}
module bolt_bores(z0,z1){for(p=bolt_pts) translate([p[0],p[1],z0]) cylinder(h=z1-z0,d=bolt_clear);}
module hex_at(p,z,h,af){translate([p[0],p[1],z]) cylinder(h=h,r=af/sqrt(3),$fn=6);}
module nut_at(p){
  // Exterior rear insertion; a small entrance flare, straight antirotation flats,
  // and the integral shoulder at the interior end. Bolt bore continues through.
  hex_at(p,-E,nut_depth+E,nut_af);
  hull(){hex_at(p,-E,E,nut_af+.65);hex_at(p,.55,E,nut_af);}
}
module usb_cut(){translate([-W/2-1,usb_y-usb_w/2,back_z+usb_z-usb_h/2]) cube([W/2-pcb_x/2+4,usb_w,usb_h]);}
module key_lip(){
  difference(){
    difference(){slab(seam-E,seam+lip_h,wall-recess_extra+lip_gap);slab(seam-2*E,seam+lip_h+E,wall+.05);}
    bosses(seam-1,seam+lip_h+1,.45);
  }
}
module rear_board_posts(){for(x=[-hole_x/2,hole_x/2],y=[-hole_y/2,hole_y/2]){
  translate([x,y,floor_t-E]) cylinder(h=back_z-floor_t+E,d=5.6);
  if(locating_pins) translate([x,y,back_z-E]) cylinder(h=pcb_t-.25+E,d=pin_d);
}}
module front_board_posts(){for(x=[-hole_x/2,hole_x/2],y=[-hole_y/2,hole_y/2]) translate([x,y,front_z+clamp_gap]) cylinder(h=face_in-front_z-clamp_gap+E,d=5.6);}
module locators(){
  // Full-height ribs, anchored to face and sidewall, printable without support.
  intersection(){
    slab(back_z-.4,face_in+E,.2);
    union(){
      for(s=[-1,1],x=[-23,23]) translate([x-1.8,s>0?pcb_y/2+board_gap:-W,back_z-.4])
        cube([3.6,W-pcb_y/2-board_gap,face_in-back_z+.4+E]);
      for(s=[-1,1],y=[-13,13]) translate([s>0?pcb_x/2+board_gap:-W,y-2,back_z-.4])
        cube([W-pcb_x/2-board_gap,4,face_in-back_z+.4+E]);
    }
  }
}
module window2d(r=.65){translate([screen_cx,screen_cy]) offset(r=r) square([screen_x-1.3,screen_y-1.3],center=true);}
module window(){
  translate([0,0,face_in-E]) linear_extrude(height=face_t+2*E) window2d();
  // A small upper relief makes the screen edges accessible with a fingertip.
  hull(){translate([0,0,T-.55]) linear_extrude(height=E) window2d();translate([0,0,T-E]) linear_extrude(height=2*E) window2d(1.15);}
}
module rear(){difference(){
  union(){
    difference(){shell_outer(0,seam);slab(floor_t,seam+E,wall);}
    key_lip();bosses(floor_t-E,seam);rear_board_posts();
  }
  // The pockets enter through the outside face, NOT through the cavity.
  for(p=bolt_pts) nut_at(p);
  bolt_bores(-E,seam+lip_h+E);usb_cut();
}}
module front(){difference(){
  union(){
    difference(){shell_outer(seam,T,true);slab(seam-E,face_in,wall);slab(seam-E,seam+lip_h+lip_gap,wall-recess_extra);}
    bosses(seam,face_in+E);front_board_posts();locators();
  }
  bolt_bores(seam-E,T+E);window();usb_cut();
}}
module front_print(){translate([0,0,T]) rotate([180,0,0]) front();}
module board_preview(){
  color([.12,.33,.22]) difference(){translate([-pcb_x/2,-pcb_y/2,back_z])cube([pcb_x,pcb_y,pcb_t]);for(x=[-hole_x/2,hole_x/2],y=[-hole_y/2,hole_y/2])translate([x,y,back_z-E]) cylinder(d=3.2,h=pcb_t+2*E);}
  color([.11,.15,.2])translate([screen_cx-30.5,-23,front_z])cube([61,46,screen_top-pcb_t]);
  color([.72,.73,.75])translate([-43.8,usb_y-4.5,back_z-3.2])cube([7,9,3.2]);
}
module bolts(){for(p=bolt_pts) color([.62,.65,.69]){
  translate([p[0],p[1],T-bolt_len]) cylinder(h=bolt_len,d=C?4:5);
  difference(){translate([p[0],p[1],T]) cylinder(h=head_h,d=head_d);hex_at(p,T+head_h-2,2+E,C?3:4);}
}}
module nuts(){for(p=bolt_pts) color([.68,.7,.73]) difference(){hex_at(p,nut_depth-(C?3.2:4),C?3.2:4,C?7:8);translate([p[0],p[1],-E]) cylinder(h=nut_depth+E,d=C?3.3:4.2);}}
module nut_coupon(){
  // Three fit choices: nominal minus .15, nominal, nominal plus .15, left to right.
  difference(){translate([-24,-8,0])cube([48,16,7]);
    for(i=[-1:1]){p=[i*15,0];hex_at(p,-E,nut_depth+E,nut_af+i*.15);hull(){hex_at(p,-E,E,nut_af+i*.15+.65);hex_at(p,.55,E,nut_af+i*.15);}translate([p[0],0,-E])cylinder(d=bolt_clear,h=7+2*E);}
  }
}
if(part=="front")front_print();
else if(part=="rear")rear();
else if(part=="collision")intersection(){front();rear();}
else if(part=="board_collision")intersection(){union(){front();rear();}board_preview();}
else if(part=="rear_view"){color([.23,.26,.29])rear();if(show_hardware)nuts();}
else if(part=="nut_coupon")nut_coupon();
else if(part=="usb_front")intersection(){front_print();translate([-W/2-1,-18,-1])cube([W/2-37+1,36,T+2]);}
else if(part=="usb_rear")intersection(){rear();translate([-W/2-1,-18,-1])cube([W/2-37+1,36,T+2]);}
else if(part=="exploded"){
  color([.23,.26,.29])rear();if(show_hardware)nuts();if(show_board)translate([0,0,12])board_preview();
  translate([0,0,28]){color([.55,.59,.62])front();if(show_hardware)bolts();}
}
else {color([.23,.26,.29])rear();if(show_board)board_preview();color([.55,.59,.62])front();if(show_hardware){bolts();nuts();}}
