/* CYD H2 v0.5 — thick-wall H, tuned for 0.6 mm nozzle.
 The H inner profile, seam and board stack are unchanged.
 The exterior is offset outwards by 0.8 mm. G remains a reference only.
 Four M3 screws through PCB's nominal 78x42 mounting pattern.
 Assembly Z=0 rear exterior; Z=T screen face; USB at -X.
 Export front and rear in their native print orientations. */
design="H"; // [G,H]
part="assembly"; // [assembly,front,rear,exploded,collision,board_collision,bolt_collision,pilot_coupon,hole_gauge]
show_board=true; show_hardware=true;
pcb_x=86; pcb_y=50; pcb_t=1.6;
hole_x=78; hole_y=42;
screen_x=59.8; screen_y=44.5; screen_cx=2.6; screen_cy=0;
glass_x=61; glass_y=46; screen_top=5.2;
back_z=9.6;
usb_y=2.5; usb_z=-1.55; usb_w=14.4; usb_h=8.4;
board_gap=.55; clamp_gap=.1;
// 2 mm structural faces, local 1.2 mm retaining lip. A's nominal glass gap retained.
face_t=2; floor_t=2; bezel_t=1.2;
glass_gap=.7; glass_side_gap=.3; window_chamfer=.25;
Gdesign=design=="G";
h_wall=2.4; // H nominal sidewall thickness; original H was 1.6
wall=Gdesign?2:h_wall; base_H=Gdesign?56:55.2;
// Through-pilot in rear; enlarge to 3.2–3.3 mm for nut mode.
pilot_d=2.6; clear_d=3.3;
seam=Gdesign?11.35:4.5; lip_h=1.25; lip_gap=.22; recess_extra=.95;
$fn=48; eps=.035;
W=Gdesign?96.4:95.6;
T=back_z+screen_top+glass_gap+bezel_t;
front_z=back_z+pcb_t; face_in=T-face_t; lip_in=T-bezel_t;
boss_r=2.6;
bolt_pts=[for(x=[-hole_x/2,hole_x/2],y=[-hole_y/2,hole_y/2])[x,y]];
module rr(w,h,r){offset(r=r) square([w-2*r,h-2*r],center=true);}
module chamferrect(w,h,c){polygon([[-w/2+c,-h/2],[w/2-c,-h/2],[w/2,-h/2+c],[w/2,h/2-c],[w/2-c,h/2],[-w/2+c,h/2],[-w/2,h/2-c],[-w/2,-h/2+c]]);}
module outer2d(){translate([screen_cx,screen_cy])if(Gdesign)rr(W,base_H,3);else offset(delta=h_wall-1.6)chamferrect(W,base_H,2.2);}
module profile(i=0){if(i==0)outer2d();else offset(delta=-i)outer2d();}
module slab(a,b,i=0){translate([0,0,a])linear_extrude(height=b-a)profile(i);}
module bosses(a,b,extra=0){intersection(){slab(a,b);union(){for(p=bolt_pts)translate([p[0],p[1],a])cylinder(h=b-a,r=boss_r+extra);}}}
module bores(a,b,d){for(p=bolt_pts)translate([p[0],p[1],a])cylinder(h=b-a,d=d);}
module pilot_leads(){for(p=bolt_pts){
  translate([p[0],p[1],-eps])cylinder(h=.55+eps,d1=3.15,d2=pilot_d);
  translate([p[0],p[1],back_z-.55])cylinder(h=.55+eps,d1=pilot_d,d2=3.15);
}}
module usb_cut(){translate([-100,usb_y-usb_w/2,back_z+usb_z-usb_h/2])cube([60,usb_w,usb_h]);}
module key_lip(){difference(){
  difference(){slab(seam-eps,seam+lip_h,wall-recess_extra+lip_gap);slab(seam-2*eps,seam+lip_h+eps,wall+.05);}
  bosses(seam-1,seam+lip_h+1,.5);
  // Interrupt ring above USB: no unsupported bridge over cable port.
  translate([-100,usb_y-usb_w/2-.6,seam-eps*2])cube([60,usb_w+1.2,lip_h+1]);
}}
module rear_board_posts(){for(x=[-hole_x/2,hole_x/2],y=[-hole_y/2,hole_y/2])translate([x,y,floor_t-eps])cylinder(h=back_z-floor_t+eps,d=5.2);}
module front_board_posts(){for(x=[-hole_x/2,hole_x/2],y=[-hole_y/2,hole_y/2])translate([x,y,front_z+clamp_gap])cylinder(h=face_in-front_z-clamp_gap+eps,d=5.2);}
module end_locators(){
  // Full-height ribs are supported by the rear skin. Outside PCB ends only.
  intersection(){slab(floor_t-eps,seam,.15);union(){for(s=[-1,1],y=[-13,13])translate([s>0?pcb_x/2+board_gap:-100,y-2.5,floor_t-eps])cube([100-pcb_x/2-board_gap,5,seam-floor_t+eps]);}}
}
module window2d(r=.65){translate([screen_cx,screen_cy])offset(r=r)square([screen_x-1.3,screen_y-1.3],center=true);}
module window(){
  translate([0,0,face_in-eps])linear_extrude(height=face_t+2*eps)window2d();
  hull(){translate([0,0,T-window_chamfer])linear_extrude(height=eps)window2d();translate([0,0,T-eps])linear_extrude(height=2*eps)window2d(.65+window_chamfer);}
  // Material over glass envelope is thinned to exactly 1.2 mm.
  translate([screen_cx,screen_cy,face_in-2*eps])linear_extrude(height=lip_in-face_in+2*eps)rr(glass_x+2*glass_side_gap,glass_y+2*glass_side_gap,.8);
}
module rear(){difference(){union(){
  difference(){slab(0,seam);slab(floor_t,seam+eps,wall);}
  key_lip();rear_board_posts();
}bores(-eps,back_z+eps,pilot_d);pilot_leads();usb_cut();}}
module front(){difference(){union(){
  difference(){slab(seam,T);slab(seam-eps,face_in,wall);slab(seam-eps,seam+lip_h+lip_gap,wall-recess_extra);}
  front_board_posts();
}bores(front_z-eps,T+eps,clear_d);window();usb_cut();}}
module front_print(){translate([0,0,T])rotate([180,0,0])front();}
module board_preview(){
  color([.12,.33,.22])difference(){translate([-pcb_x/2,-pcb_y/2,back_z])cube([pcb_x,pcb_y,pcb_t]);for(x=[-hole_x/2,hole_x/2],y=[-hole_y/2,hole_y/2])translate([x,y,back_z-eps])cylinder(d=3.2,h=pcb_t+2*eps);}
  color([.10,.15,.2])translate([screen_cx-glass_x/2,screen_cy-glass_y/2,front_z])cube([glass_x,glass_y,screen_top-pcb_t]);
  color([.72,.73,.75])translate([-43.8,usb_y-4.5,back_z-3.2])cube([7,9,3.2]);
}
module bolts(){for(p=bolt_pts)color([.64,.67,.72]){
  translate([p[0],p[1],T-16])cylinder(h=16,d=3);
  difference(){translate([p[0],p[1],T])cylinder(h=3,d=5.5);translate([p[0],p[1],T+1.5])cylinder(h=1.5+eps,r=2.5/sqrt(3),$fn=6);}
}}
module pilot_coupon(){difference(){translate([-17,-5,0])cube([34,10,back_z]);for(i=[-1:1])translate([i*11,0,-eps])cylinder(h=back_z+2*eps,d=pilot_d+i*.1);}}
module hole_gauge(){difference(){linear_extrude(height=1.2)union(){
 for(p=bolt_pts)translate(p)circle(d=5.6);
 for(x=[-hole_x/2,hole_x/2])translate([x-1,-24.8])square([2,49.6]);
 for(y=[-24,24])translate([-hole_x/2-1,y-.8])square([hole_x+2,1.6]);
 }bores(-eps,1.2+eps,clear_d);}}
if(part=="hole_gauge")hole_gauge();
else if(part=="bolt_collision")intersection(){union(){front();board_preview();}bores(back_z+eps,T-eps,3);}
else if(part=="front")front_print();
else if(part=="rear")rear();
else if(part=="collision")intersection(){front();rear();}
else if(part=="board_collision")intersection(){union(){front();rear();}board_preview();}
else if(part=="pilot_coupon")pilot_coupon();
else if(part=="exploded"){color([.24,.28,.31])rear();if(show_board)translate([0,0,10])board_preview();translate([0,0,23]){color([.55,.59,.63])front();if(show_hardware)bolts();}}
else {color([.24,.28,.31])rear();if(show_board)board_preview();color([.55,.59,.63])front();if(show_hardware)bolts();}
