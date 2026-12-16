/* CYD H5-R4 C/N — owner fit refinements. Units mm.
   Source datums inherited from H3/H3-B. USB at -X; +Y microSD;
   screen offset +2.6 X. Rear exterior Z=0, front exterior Z=T.
   C: outer silhouette centred on screen; N: centred on PCB.
   Use variant="C" or "N"; part="front", "rear", "bezel_coupon", etc.
   R4 front and rear must be used together. Front-only USB notch; rear button and LED test bores. See README. */
variant="N"; // [C,N]
part="assembly"; // [assembly,front,rear,rear_plain,bezel_coupon,seat_coupon,flex_coupon,usb_front,usb_rear,location_gauge,collision,board_collision,exploded]
show_board=true;
pcb_x=86; pcb_y=50; pcb_t=1.6;
usb_hole_x=-40; wifi_hole_x=39; hole_y=42; // R4: USB pair shifted -1 mm; Wi-Fi pair unchanged
// R3: extend R2 59 mm throat by 1 mm at USB (-X); fixed Wi-Fi edge.
// Keep screen_cx as the glass and enclosure datum; do not shift the glass.
screen_x=60; screen_y=44.5; screen_cx=2.6; screen_cy=0;
window_cx=screen_cx+(58.5-screen_x)/2;
// H4 glass relief envelope retained. Rounded solid lands replace tubular islands.
relief_x=73; relief_r=.25;
// USB-end photograph (unpowered fit, broken-away wall) suggests touch flex is
// near +Y, beside the (-39,+21) mount. These are conservative CAD estimates,
// not caliper measurements. +1 matches the photo; -1 mirrors the branch.
touch_side=1; // [-1,1]
usb_flex_x0=-43.2; usb_flex_x1=-30.0;
usb_lcd_y0=-18.5; usb_lcd_y1=11.5;
touch_y0=7.0; touch_y1=23.0;
other_flex_x0=32.5; other_flex_x1=43.2; other_flex_halfwidth=15.0;
land_r=3.0; // preserves the former 6 mm diameter envelope facing the cable

glass_x=66.2; glass_y=48.8; screen_top=5.2; // prior provisional preview ONLY
back_z=9.15; face_t=2; floor_t=2; bezel_t=1;
T=15.4; // fixed exterior thickness; rear posts +0.4, front lands -0.4
front_z=back_z+pcb_t; face_in=T-face_t; lip_in=T-bezel_t;
clamp_gap=.1;
// R4: USB notch cut only from front seam, 3 mm shallower; rear wall closed.
usb_y=2; usb_w=12.4; usb_front_depth=4.3; // R3: upper edge Z=11.8; R4: Z=8.8
front_inner_r=3; // radius at concave front pocket corners in XY
// H3 USB exterior X=-46; H4 X=-45, PCB -43, cavity -43.2.
// Long wall nominal 2.4, USB short wall 1.8; fill non-board end surplus.
inner_x=86.4; inner_y=50.5; long_wall=2.65; end_wall=1.8; // keep outer width 55.8
outer_cx=variant=="C"?screen_cx:0;
outer_x=inner_x+2*end_wall+2*outer_cx;
outer_y=inner_y+2*long_wall;
seam=4.5; clear_d=3.3; pilot_d=2.6;
// Continuous butt joint eliminates the original thin registration tongue;
// four PCB-datum screws align both halves. No extra interior key intrusion.
$fn=48; eps=.025; e=.025;
bolt_pts=[for(x=[usb_hole_x,wifi_hole_x],y=[-hole_y/2,hole_y/2])[x,y]];
module rr(w,h,r){offset(r=r) square([w-2*r,h-2*r],center=true);}
module chamferrect(w,h,c){polygon([[-w/2+c,-h/2],[w/2-c,-h/2],[w/2,-h/2+c],[w/2,h/2-c],[w/2-c,h/2],[-w/2+c,h/2],[-w/2,h/2-c],[-w/2,-h/2+c]]);}
module outer2d(){translate([outer_cx,0])chamferrect(outer_x,outer_y,2.2);}
module slab(a,b){translate([0,0,a])linear_extrude(height=b-a)outer2d();}
module cavity(a,b,r=.10){translate([0,0,a])linear_extrude(height=b-a)rr(inner_x,inner_y,r);}
module bores(a,b,d){for(p=bolt_pts)translate([p[0],p[1],a])cylinder(h=b-a,d=d);}
module pilot_leads(){for(p=bolt_pts){
 translate([p[0],p[1],-eps])cylinder(h=.55+eps,d1=3.15,d2=pilot_d);
 translate([p[0],p[1],back_z-.55])cylinder(h=.55+eps,d1=pilot_d,d2=3.15);
}}
module usb_cut(){translate([-100,usb_y-usb_w/2,seam-eps])cube([60,usb_w,usb_front_depth+eps]);}
module rear_posts(){for(p=bolt_pts)translate([p[0],p[1],floor_t-eps])cylinder(h=back_z-floor_t+eps,d=5.2);}
seat_z=front_z+clamp_gap;
// Rectangular relief with optional small radii, specified by bounding limits.
module pocket2d(x0,x1,y0,y1,r=.6){
 translate([(x0+x1)/2,(y0+y1)/2])rr(x1-x0,y1-y0,r);
}
module usb_land2d(s){
 // R2: fill the rearward gap between each mounting land and the USB end
 // wall. Preserve the original rounded inward tip and the cable-facing
 // boundary at |Y|=18. Do not grow toward the screen (+X).
 hull(){for(x=[-45,usb_hole_x],y=[21,26.3])translate([x,s*y])circle(r=land_r);}
}
module non_usb_land2d(s){
 // Rounded solid corner, with its innermost X extent +36 mm. The radius
 // follows the original screw-land envelope, and the fill is outboard.
 hull(){for(x=[wifi_hole_x,43.5],y=[21,26.3])translate([x,s*y])circle(r=land_r);}
}
module lands2d(){intersection(){outer2d();union(){for(s=[-1,1]){usb_land2d(s);non_usb_land2d(s);}}}}
// R3: cut the glass-relief region all the way to the long-edge cavity boundary.
// Overshoot in Y, then clip with rr(inner_x,inner_y,.10) in relief2d().
// This eliminates both thin residual rails without cutting the outer walls.
module glass_relief2d(){translate([screen_cx,0])rr(relief_x,inner_y+2,relief_r);}
module usb_lcd_relief2d(){pocket2d(usb_flex_x0,usb_flex_x1,usb_lcd_y0,usb_lcd_y1,.65);}
module touch_relief2d(){scale([1,touch_side])pocket2d(usb_flex_x0,usb_flex_x1,touch_y0,touch_y1,.65);}
module other_flex_relief2d(){pocket2d(other_flex_x0,other_flex_x1,-other_flex_halfwidth,other_flex_halfwidth,.75);}
// R2: clear the entire transition between glass and USB flex pockets.
// This removes residual ledges outside the actual mounting land profiles.
module usb_transition_relief2d(){
 pocket2d(-43.225,-29.5,-25.525,25.525,.10);
}
module relief2d(){difference(){intersection(){rr(inner_x,inner_y,front_inner_r);union(){glass_relief2d();usb_lcd_relief2d();touch_relief2d();usb_transition_relief2d();other_flex_relief2d();}}lands2d();}}
module seating_cavity2d(){difference(){rr(inner_x,inner_y,front_inner_r);lands2d();}}
module window2d(r=.65){translate([window_cx,screen_cy])offset(r=r)square([screen_x-1.3,screen_y-1.3],center=true);}
module window(){
 translate([0,0,face_in-eps])linear_extrude(height=face_t+2*eps)window2d();
 // Retain H4's 0.25 mm per-side entry chamfer; throat is 60 x 44.5; original Wi-Fi edge fixed.
 hull(){translate([0,0,T-.25])linear_extrude(height=eps)window2d();translate([0,0,T-eps])linear_extrude(height=2*eps)window2d(.9);}
}
module rear_plain(){difference(){union(){difference(){slab(0,seam);cavity(floor_t,seam+eps);}rear_posts();}bores(-eps,back_z+eps,pilot_d);pilot_leads();}}
module front(){difference(){
 slab(seam,T);
 // Clear the full PCB envelope below the revised R3 mounting plane.
 cavity(seam-eps,seat_z,front_inner_r);
 // Subtract only the required clearance above the plane, leaving continuous
 // filleted corner masses integral with the sidewalls and face.
 translate([0,0,seat_z-eps])linear_extrude(height=face_in-seat_z+2*eps)seating_cavity2d();
 translate([0,0,face_in-eps])linear_extrude(height=lip_in-face_in+eps)relief2d();
 bores(front_z-eps,T+eps,clear_d);window();usb_cut();
}}
module front_print(){translate([0,0,T])rotate([180,0,0])front();}
module board_preview(){
 // Rounded PCB corners are provisional; photo suggests ~2-3 mm.
 color([.12,.33,.22])difference(){translate([0,0,back_z])linear_extrude(height=pcb_t)rr(pcb_x,pcb_y,2.5);for(p=bolt_pts)translate([p[0],p[1],back_z-eps])cylinder(d=3.2,h=pcb_t+2*eps);}
 color([.1,.15,.2])translate([screen_cx-glass_x/2,-glass_y/2,front_z])cube([glass_x,glass_y,screen_top-pcb_t]);
}
// Original H3-B photo-based switch contact coordinates, not offset cap centres.
// Two direct round holes to inspect alignment or insert a blunt probe.
reset_switch=[33.0,-18.6]; boot_switch=[28.8,-18.6]; // user correction -1 X, +2 Y
// LED1 estimate from rear-view PCB photos; USB at -X, microSD at +Y.
led_xy=[12.5,13.0]; led_d=4.0;
button_test_d=3.6;
module rear(){difference(){rear_plain();for(p=[reset_switch,boot_switch])translate([p[0],p[1],-eps])cylinder(d=button_test_d,h=T+2*eps);translate([led_xy[0],led_xy[1],-eps])cylinder(d=led_d,h=T+2*eps);}}
module bezel_coupon(){intersection(){front_print();translate([-100,-100,-eps])cube([200,200,face_t+eps]);}}
// Unlike the previous 2 mm coupon, these retain the full seating datum
// and cable pockets, so the actual PCB can be placed on the four lands.
module seat_coupon(){intersection(){front_print();translate([-100,-100,-eps])cube([200,200,T-seat_z+eps]);}}
module flex_coupon(){intersection(){seat_coupon();translate([-100,-100,-eps])cube([72,200,T]);}}
module usb_front(){intersection(){front_print();translate([-100,-100,-1])cube([66,200,T+2]);}}
module usb_rear(){intersection(){rear();translate([-100,-100,-1])cube([66,200,T+2]);}}
module loc_gauge(){difference(){linear_extrude(height=1.2)union(){
 for(p=bolt_pts)translate(p)circle(d=6);
 for(y=[-21,21])translate([usb_hole_x,y-1])square([wifi_hole_x-usb_hole_x,2]);
 for(x=[usb_hole_x,wifi_hole_x])translate([x-1,-21])square([2,42]);
 for(s=[reset_switch,boot_switch])hull(){translate(s)circle(d=3.6);translate([s[0],-21])circle(d=3.6);}
 }bores(-eps,1.2+eps,3.3);for(s=[reset_switch,boot_switch])translate([s[0],s[1],-eps])cylinder(h=1.2+2*eps,d=1.6);}}
if(part=="front")front_print();
else if(part=="rear")rear();
else if(part=="rear_plain")rear_plain();
else if(part=="bezel_coupon")bezel_coupon();
else if(part=="seat_coupon")seat_coupon();
else if(part=="flex_coupon")flex_coupon();
else if(part=="usb_front")usb_front();
else if(part=="usb_rear")usb_rear();
else if(part=="location_gauge")loc_gauge();
else if(part=="collision")intersection(){front();rear();}
else if(part=="board_collision")intersection(){union(){front();rear();}board_preview();}
else if(part=="exploded"){color([.28,.34,.39])rear();if(show_board)translate([0,0,10])board_preview();translate([0,0,23])color([.68,.74,.78])front();}
else {color([.28,.34,.39])rear();if(show_board)board_preview();color([.68,.74,.78])front();}
