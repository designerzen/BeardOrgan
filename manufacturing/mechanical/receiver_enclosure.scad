// Beard Organ — Receiver Base Station Enclosure (Parametric OpenSCAD)
// Matches PCB: manufacturing/pcb/receiver-midi (98.0 x 56.0 mm, M3 inset 4.0 mm)
// Recommended Process: MJF/SLS Nylon PA12, SLA Tough Resin, FDM PETG, or ABS Injection Molding
// RF Note: Lid MUST be non-metallic (ABS/PA12/PETG) above micro:bit 2.4 GHz PCB antenna.

$fn = 48;

// External enclosure dimensions (mm)
box_w = 106.0;
box_d = 64.0;
base_h = 24.0;
lid_h = 6.0;
wall = 2.4;
corner_r = 3.0;

// M3 heat-set insert boss positions matching 98x56 PCB corner holes (inset 4mm + 4mm offset)
boss_pts = [
  [8.0, 8.0],
  [98.0, 8.0],
  [8.0, 56.0],
  [98.0, 56.0]
];

module rounded_box(w, d, h, r) {
  hull() {
    for (x = [r, w - r], y = [r, d - r])
      translate([x, y, 0]) cylinder(r = r, h = h);
  }
}

module receiver_base() {
  difference() {
    union() {
      difference() {
        rounded_box(box_w, box_d, base_h, corner_r);
        translate([wall, wall, wall])
          rounded_box(box_w - 2*wall, box_d - 2*wall, base_h, max(1.0, corner_r - wall/2));
      }
      // 4x M3 PCB standoffs (5.0 mm tall above floor; accepts M3x4mm brass heat-set inserts)
      for (p = boss_pts) {
        translate([p[0], p[1], wall])
          cylinder(d = 7.4, h = 5.0);
      }
    }

    // M3 heat-set insert pilot holes (Ø4.0 mm x 4.5 mm deep)
    for (p = boss_pts) {
      translate([p[0], p[1], wall + 0.5])
        cylinder(d = 4.0, h = 5.0);
    }

    // Front wall (-Y): Micro-USB port cutout (14 x 8 mm)
    translate([28.0, -1, 7.0]) cube([14.0, wall + 2, 8.0]);

    // Rear wall (+Y): DIN-5 MIDI OUT (Ø15.5mm), 3.5mm TRS-A (Ø6.5mm), Panic Jack (Ø6.5mm), DIN-5 MIDI IN (Ø15.5mm)
    translate([24.0, box_d + 1, 14.5]) rotate([90, 0, 0]) cylinder(d = 15.5, h = wall + 2);
    translate([48.0, box_d + 1, 13.0]) rotate([90, 0, 0]) cylinder(d = 6.5, h = wall + 2);
    translate([64.0, box_d + 1, 13.0]) rotate([90, 0, 0]) cylinder(d = 6.5, h = wall + 2);
    translate([86.0, box_d + 1, 14.5]) rotate([90, 0, 0]) cylinder(d = 15.5, h = wall + 2);
  }
}

module receiver_lid() {
  difference() {
    union() {
      rounded_box(box_w, box_d, 3.0, corner_r);
      // Inner lip for light-tight snap alignment
      translate([wall + 0.25, wall + 0.25, 3.0])
        difference() {
          rounded_box(box_w - 2*wall - 0.5, box_d - 2*wall - 0.5, lid_h - 3.0, 1.5);
          translate([1.8, 1.8, -0.5])
            rounded_box(box_w - 2*wall - 4.1, box_d - 2*wall - 4.1, lid_h, 1.0);
        }
    }
    // 26 x 26 mm viewing window over micro:bit 5x5 LED matrix (RSSI + active note HUD)
    translate([19.0, 15.0, -0.5]) cube([26.0, 26.0, 4.5]);
    // 2x tactile button relief holes for micro:bit Button A (Panic) & Button B (Octave)
    translate([10.5, 28.0, -0.5]) cylinder(d = 6.5, h = 4.5);
    translate([53.5, 28.0, -0.5]) cylinder(d = 6.5, h = 4.5);
    // 5mm MIDI TX Activity LED window
    translate([60.0, 34.0, -0.5]) cylinder(d = 5.2, h = 4.5);
    // 4x M3 countersunk corner lid screws
    for (p = boss_pts) {
      translate([p[0], p[1], -0.5]) cylinder(d = 3.4, h = 4.5);
    }
  }
}

// Render part selector: "both", "base", or "lid"
part = "both";
if (part == "base" || part == "both") receiver_base();
if (part == "lid") receiver_lid();
if (part == "both") translate([0, box_d + 14, 0]) receiver_lid();
