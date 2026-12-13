/* CYD two-part enclosures, v0.1 — nominal ESP32-2432S028R / CYD2USB.
   Units mm. Print coordinates: rear flat down; front screen face down.
   Use -D 'design="A"' -D 'part="front"' (or rear / assembly / usb_front / usb_rear).
   USB is at x=-43, positive y towards the microSD side.
   Measure USB position on YOUR board: the defaults are provisional.
*/

design = "A"; // [A,B]
part = "assembly"; // [assembly,exploded,front,rear,usb_front,usb_rear]
show_board = true;
// Board references
pcb_x = 86; pcb_y = 50; pcb_t = 1.6;
hole_x = 78; hole_y = 42;
screen_x = 59.8; screen_y = 44.5; screen_cx = 2.6; screen_cy = 0;
// Surface of touch glass above back of PCB (nominal)
screen_top = 5.2;
usb_y = 2.5; // measure from centre of short edge; + toward microSD
usb_z = -1.55; // relative to PCB back; adjust for connector/plug
usb_w = 14.4; usb_h = 8.4;
// Set true only after verifying hole positions on the actual PCB.
locating_pins = false;
pin_d = 2.2;
board_gap = 0.55; // side clearance to locator tabs
clamp_gap = 0.15; // no preload on board
$fn = 64;
E = 0.04;
A = design == "A";
W = A ? 107 : 115;
H = A ? 57 : 60;
T = A ? 17.8 : 20.2;
seam = A ? 4.5 : 8.0;
floor_t = A ? 2.3 : 2.6;
face_t = A ? 2.3 : 2.4;
wall = A ? 2.5 : 2.8;
back_z = A ? 9.6 : 11.6;
front_z = back_z + pcb_t;
face_in = T-face_t;
bolt_x = A ? 48.5 : 50.7;
bolt_y = A ? 19.0 : 19.5;
boss_r = A ? 4.5 : 6.2;
bolt_clear = A ? 4.5 : 5.5;
pilot = 3.4; // M4 machine screw, cut/tap pilot if necessary; test coupon
pilot_top = 16.4;
nut_af = 8.15; // M5 hex nut nominal AF 8; tune for your printer
nut_t = 4.2; nut_z = 12.8; // 4 mm nut; M5x18 bolt extends through
lip_h = 1.6;
lip_gap = 0.25;
recess_extra = 1.15;
edge_bevel = A ? 0.55 : 1.05;
corner = A ? 3.0 : 5.5;

module shape(w,h,r){
  if(A) offset(r=max(.15,r)) square([w-2*max(.15,r),h-2*max(.15,r)],center=true);
  else {
    c=max(.2,r);
    polygon([[-w/2+c,-h/2],[w/2-c,-h/2],[w/2,-h/2+c],[w/2,h/2-c],
             [w/2-c,h/2],[-w/2+c,h/2],[-w/2,h/2-c],[-w/2,-h/2+c]]);
  }
}
module profile(inset=0){shape(W-2*inset,H-2*inset,max(.25,corner-inset));}
module slab(z0,z1,inset=0){translate([0,0,z0]) linear_extrude(height=z1-z0) profile(inset);}
module bevel(z0,z1,i0,i1){
  hull(){slab(z0,z0+E,i0); slab(z1-E,z1,i1);}
}
module posts(z0,z1,r){for(x=[-bolt_x,bolt_x],y=[-bolt_y,bolt_y])
  translate([x,y,z0]) cylinder(h=z1-z0,r=r);}
module bolt_bores(z0,z1,d){for(x=[-bolt_x,bolt_x],y=[-bolt_y,bolt_y])
  translate([x,y,z0]) cylinder(h=z1-z0,d=d);}
module usb_cut(){
  // Full plug-overmold clearance, not just receptacle. Both halves use the same cut.
  translate([-W/2-1,usb_y- usb_w/2,back_z+usb_z-usb_h/2])
    cube([W/2-pcb_x/2+4,usb_w,usb_h]);
}
module rear_outer(){union(){bevel(0,edge_bevel,edge_bevel,0);slab(edge_bevel-E,seam,0);}}
module front_outer(){union(){slab(seam,T-edge_bevel+E,0);bevel(T-edge_bevel,T,0,edge_bevel);}}
module key_lip(){
  // Rabbet lives in wall thickness, outside the PCB envelope.
  difference(){
    difference(){slab(seam-E,seam+lip_h,wall-recess_extra+lip_gap);
      slab(seam-2*E,seam+lip_h+E,wall+.05);}
    posts(seam-1,seam+lip_h+1,boss_r+.35);
  }
}
module board_rear_posts(){
  for(x=[-hole_x/2,hole_x/2],y=[-hole_y/2,hole_y/2]){
    translate([x,y,floor_t-E]) cylinder(h=back_z-floor_t+E,d=5.6);
    if(locating_pins) translate([x,y,back_z-E]) cylinder(h=pcb_t-.25+E,d=pin_d);
  }
}
module board_front_posts(){
  for(x=[-hole_x/2,hole_x/2],y=[-hole_y/2,hole_y/2])
    translate([x,y,front_z+clamp_gap]) cylinder(h=face_in-front_z-clamp_gap+E,d=5.6);
}
module locators(){
  // Four long-side registration tabs, away from corners and USB. Their top is below
  // screen glass; the interior face locates the PCB edge, not the touch panel.
  for(s=[-1,1],x=[-30,30]){
    y0=pcb_y/2+board_gap;
    translate([x-3,s>0?y0:-(H/2-wall+.15),back_z-.65])
      cube([6,H/2-wall+.15-y0,pcb_t+1.1]);
  }
  // End stops in the centre-free zones, outside the PCB. USB side tabs avoid plug.
  for(s=[-1,1],y=[-13,13]){
    x0=pcb_x/2+board_gap;
    translate([s>0?x0:-(W/2-wall+.15),y-2.5,back_z-.65])
      cube([W/2-wall+.15-x0,5,pcb_t+1.1]);
  }
}
module nut_slots(){
  // Side loaded from the central cavity. Nut is axially captured by solid plastic
  // BELOW it, so tightening cannot pull it out in the direction of the screw.
  for(s=[-1,1],y=[-bolt_y,bolt_y]){
    x=s*bolt_x;
    translate([x,y,nut_z]) cylinder(h=nut_t,r=nut_af/sqrt(3),$fn=6);
    translate([s>0?x-9:x,y-nut_af/2,nut_z]) cube([9,nut_af,nut_t]);
  }
}
module rear(){
  difference(){
    union(){
      difference(){rear_outer();slab(floor_t,seam+E,wall);}
      key_lip();
      posts(floor_t-E,seam,boss_r);
      board_rear_posts();
    }
    bolt_bores(-E,seam+lip_h+E,bolt_clear);
    usb_cut();
  }
}
module front(){
  difference(){
    union(){
      difference(){
        front_outer();
        slab(seam-E,face_in,wall);
        slab(seam-E,seam+lip_h+lip_gap,wall-recess_extra);
      }
      posts(seam,T-edge_bevel-E,boss_r);
      // Bosses are fully connected to the face and sidewall.
      board_front_posts();
      locators();
    }
    // Rectangular touchscreen window with small bevel at face (45 deg).
    translate([screen_cx,screen_cy,face_in-E]) linear_extrude(height=face_t+2*E)
      offset(r=.65) square([screen_x-1.3,screen_y-1.3],center=true);
    hull(){
      translate([screen_cx,screen_cy,T-.7]) linear_extrude(height=E)
        offset(r=.65) square([screen_x-1.3,screen_y-1.3],center=true);
      translate([screen_cx,screen_cy,T-E]) linear_extrude(height=2*E)
        offset(r=1.25) square([screen_x-1.3,screen_y-1.3],center=true);
    }
    usb_cut();
    if(A) bolt_bores(seam-E,pilot_top,pilot);
    else {bolt_bores(seam-E,18.8,bolt_clear); nut_slots();}
  }
}
module front_print(){translate([0,0,T]) rotate([180,0,0]) front();}
module board_preview(){
  color([.82,.65,.13]) difference(){translate([-pcb_x/2,-pcb_y/2,back_z])cube([pcb_x,pcb_y,pcb_t]);
    for(x=[-hole_x/2,hole_x/2],y=[-hole_y/2,hole_y/2])translate([x,y,back_z-E]) cylinder(d=3.2,h=pcb_t+2*E);}
  color([.14,.19,.23])translate([screen_cx-30.5,-23,front_z])cube([61,46,screen_top-pcb_t]);
  color([.72,.73,.75])translate([-43.8,usb_y-4.5,back_z-3.2])cube([7,9,3.2]);
}
if(part=="collision") intersection(){rear();front();}
else if(part=="front") front_print();
else if(part=="rear") rear();
else if(part=="usb_front") intersection(){front_print();translate([-W/2-1,-H/2-1,-1])cube([W/2-32+1,H+2,T+2]);}
else if(part=="usb_rear") intersection(){rear();translate([-W/2-1,-H/2-1,-1])cube([W/2-32+1,H+2,T+2]);}
else if(part=="exploded") {color([.20,.23,.26]) rear(); if(show_board) translate([0,0,12]) board_preview(); color([.48,.51,.54])translate([0,0,29])front();}
else {color([.20,.23,.26])rear();if(show_board)board_preview();color([.48,.51,.54])front();}
