part = 1;
kind = "extender";
width = 5;
height = 5;
depth = 120;
diameter = 8;
outside = 8;
count = 1;

// Wall-mounted wire case. Original centred layout or a single bed-aligned print.
$fn = 50;
cap = kind == "end_cap";
half = depth/2;
x = 7.5*(width-2);
y = 7.5*(height-1);
spread = (width+1)*15;

module slab(w,h,d) {
    hull() for(i=[-1,1],j=[-1,1])
        translate([i*(7.5*w-5.5),j*(7.5*h-5.5),-d/2]) cylinder(h=d,r=5);
}
module bore(r) { translate([0,0,-half-1]) cylinder(h=depth+2,r=r); }

module pocket(side=0) {
    radius = side==0 ? 3.462 : 3.512;
    cylinder(h=side==0 ? 2.5 : 2.6,r=radius,$fn=6);
    for(h=[-0.3,2.5]) translate([-1.75,-3.25,h]) cube([3.5,6.5,0.3]);
    for(h=[-0.6,2.8]) translate([-1.75,-1.75,h]) cube([3.5,3.5,0.3]);
    if(side!=0) translate([side==1 ? -20 : 0,-3.5053,0]) cube([20,7.0106,2.6]);
}

module fasteners(top) {
    for(i=[-1,1],j=[-1,1]) {
        translate([i*x,j*y,0]) {
            if(cap) {
                if(top) translate([0,0,half-1.9]) cylinder(h=3.8,r1=1.8,r2=5.4);
                else translate([0,0,-half]) pocket();
            } else if(i!=j) {
                translate([0,0,-1.9]) cylinder(h=1.9,r1=1.8,r2=3.6);
                cylinder(h=half+1,r=3.6);
            } else rotate([0,0,90]) pocket(i);
        }
        if(!cap || !top) translate([i*(x-15),j*y,0]) {
            bore(2.125);
            translate([0,0,(cap ? 0 : half)-3]) cylinder(h=6,r1=2.125,r2=5.375);
        }
    }
    for(j=[-1,1],i=[1-width:width-1])
        translate([i*7.5,j*y,0]) bore(i%2==0 ? 3.25 : 1.8);
}

module slots() {
    if(count==1) for(i=[-1,1])
        translate([i*7.5*(width-1)-7.5,i*(y-15),cap ? 0 : -7.5])
            rotate([0,90,0]) cylinder(h=15,d=diameter);
    if(count==4) for(i=[-1,1],k=[-1.5,-0.5,0.5,1.5],
                    z=(cap ? [0] : (kind=="double" ? [-half,half] : [-half])))
        translate([i*7.5*(width-1)-7.5,k*15,z])
            rotate([0,90,0]) cylinder(h=15,d=diameter);
}
module shell(top) {
    difference() {
        slab(width,height,depth);
        fasteners(top);
        slots();
        slab(width-0.5,height-1.5,cap ? depth-3 : depth+2);
    }
}
module insert() {
    difference() {
        union() {
            cylinder(h=15,d=outside-0.5,center=true);
            translate([0,0,2.125]) cylinder(h=5.375,d=12);
            translate([-7,-4.5,-7.5]) cube([7,9,5.375]);
        }
        cylinder(h=17,d=diameter+0.25,center=true);
    }
}
module component(index) {
    if(kind=="gland") intersection() {
        rotate([index==1 ? 0 : 180,0,0]) insert();
        translate([-10,-10,-10]) cube([20,10,20]);
    }
    else if(cap) intersection() {
        rotate([index==1 ? 0 : 180,0,0]) shell(index==2);
        translate([-150,-150,-depth]) cube([300,300,depth]);
    }
    else shell(false);
}

if(part==0) {
    component(1);
    if(cap || kind=="gland") translate([spread,0,0]) component(2);
} else if(kind=="gland") rotate([-90,0,0]) component(part);
else translate([0,0,half]) component(part);
