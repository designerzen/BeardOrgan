// Beard Organ — Inside-Hat Crown Cradle & 2xAAA Counterweight Clip (Parametric OpenSCAD)
// Matches PCB: manufacturing/pcb/hat-carrier (56.0 x 38.0 mm) + BBC micro:bit (51.6 x 42.0 mm)
// Recommended Process: Flexible TPU 95A or Lightweight PETG / SLS PA12 (skin-safe smooth edges)

$fn = 40;

module hat_crown_cradle() {
  w = 60.0;
  d = 44.0;
  h = 6.0;
  difference() {
    union() {
      // Smooth low-profile tray (protects head from PCB solder pins & insulates sweat)
      cube([w, d, 2.0]);
      // Side retention walls
      cube([2.0, d, h]);
      translate([w - 2.0, 0, 0]) cube([2.0, d, h]);
      cube([w, 2.0, h]);
      translate([0, d - 2.0, 0]) cube([w, 2.0, h]);
      // Left & right Velcro / sewing wing tabs
      translate([-8.0, 12.0, 0]) cube([8.0, 20.0, 2.0]);
      translate([w, 12.0, 0]) cube([8.0, 20.0, 2.0]);
    }
    // Stitch / Velcro strap slots in wing tabs
    translate([-5.5, 15.0, -0.5]) cube([2.5, 14.0, 3.0]);
    translate([w + 3.0, 15.0, -0.5]) cube([2.5, 14.0, 3.0]);
    // 4x M3 mounting pass-throughs matching hat-carrier PCB
    for (p = [[6.0, 37.0], [54.0, 37.0], [6.0, 19.0], [54.0, 19.0]])
      translate([p[0], p[1], -0.5]) cylinder(d = 3.2, h = 3.5);
    // Front wire-exit channel for JST-PH chin-sensor & NeoPixel cables
    translate([10.0, d - 3.0, 2.0]) cube([40.0, 4.0, h]);
  }
}

module hat_battery_clip() {
  // Holds standard switched 2xAAA JST-PH battery box (53 x 25 x 14 mm) at rear sweatband
  bw = 56.0;
  bd = 28.0;
  bh = 16.0;
  difference() {
    union() {
      cube([bw, bd, 2.0]);
      cube([2.2, bd, bh]);
      translate([bw - 2.2, 0, 0]) cube([2.2, bd, bh]);
      cube([bw, 2.2, bh]);
      // Rear sweatband spring clip tongue (clips over hatband behind head for balance)
      translate([16.0, 6.0, -3.5]) cube([24.0, 18.0, 3.5]);
      translate([16.0, 22.0, -3.5]) cube([24.0, 2.2, 5.5]);
    }
    // Access window for battery-box ON/OFF slide switch
    translate([20.0, 8.0, -0.5]) cube([16.0, 12.0, 3.0]);
  }
}

part = "both";
if (part == "cradle" || part == "both") hat_crown_cradle();
if (part == "clip") hat_battery_clip();
if (part == "both") translate([0, 56.0, 0]) hat_battery_clip();
