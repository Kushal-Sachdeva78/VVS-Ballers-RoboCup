#!/usr/bin/env python3
"""Write the simplified 3D model of the Power board's DC-DC converter modules.

The Power board carries three converter modules: the step-up (boost) module for
the solenoid supply (an XL6019 module in the BOM) and the 5 V and 3.3 V
step-down (buck) modules. Each is a small module board soldered onto four single
pins (IN, IN GND, OUT, OUT GND), and the Power board's silkscreen marks its
outline. This script writes the one STEP model that stands in for all three in
KiCad's 3D viewer and renders. It is a plain model, not a measured one:

  module board  43 x 20 x 1.6 mm with its pins 39 x 16 mm apart, 2 mm in from
                the edges: the outline on the Power board's silkscreen and its
                pin pads. It rests on the 2.54 mm plastic of the board's pin
                headers, as on the built board.
  regulator     a TO-263-5 package, the XL6019's package: body 10.0 x 9.25 mm
                and 4.4 mm high, a 1.0 mm tab and five 0.8 mm leads on a 1.7 mm
                pitch reaching 4.7 mm out (the TO-263-5 outline of KiCad's
                TO-263-5 footprint and model). The buck modules' regulators are
                not recorded; the same body stands in for them.
  inductor      a drum about 10 mm across and 5.4 mm high.

The inductor's size and the positions of the regulator and the inductor on the
module are approximate, from the photos of the built board in
Docs/Images/Electronics; the modules' trimmer, capacitors and diode are left out.

The model's origin is the module's IN pin (Step_Up_IN1, Step_Down_IN_5V1 and
Step_Down_IN_3.3V1 on the Power board, which carry the model), with the OUT pins
39 mm to its right and the GND pins 16 mm below, as seen from the top of the board.

    python tools/make_dcdc_model.py     # rewrites PCB/3d-models/DC-DC_Module_43x20mm.step
"""
import math
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
OUT = REPO / "RoboCup Internationals 2025-26" / "PCB" / "3d-models" / "DC-DC_Module_43x20mm.step"

HEADER_Z = 2.54           # height of the pin headers' plastic the module rests on
BOARD_T = 1.6             # module board thickness
TOP = HEADER_Z + BOARD_T  # top surface of the module board

BLUE = (0.13, 0.30, 0.66)
BLACK = (0.08, 0.08, 0.08)
METAL = (0.78, 0.78, 0.80)
DARK = (0.18, 0.18, 0.18)


def num(v):
    """A STEP real: always with a decimal point, no negative zero."""
    if abs(v) < 1e-9:
        v = 0.0
    return f"{v:.6f}".rstrip("0")


def vec(v):
    return ",".join(num(c) for c in v)


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def unit(v):
    n = math.sqrt(sum(c * c for c in v))
    return tuple(c / n for c in v)


def newell(points):
    """Normal of a planar polygon (counter-clockwise seen from the front)."""
    nx = ny = nz = 0.0
    for i, (x1, y1, z1) in enumerate(points):
        x2, y2, z2 = points[(i + 1) % len(points)]
        nx += (y1 - y2) * (z1 + z2)
        ny += (z1 - z2) * (x1 + x2)
        nz += (x1 - x2) * (y1 + y2)
    return unit((nx, ny, nz))


def prism(poly, lo, hi, axis="z"):
    """Vertices and faces of a polygon extruded from lo to hi along an axis.

    poly is counter-clockwise seen from the + end of the axis; its points are
    (x, y) for axis z and (y, z) for axis x.
    """
    def place(p, w):
        return (p[0], p[1], w) if axis == "z" else (w, p[0], p[1])

    n = len(poly)
    verts = [place(p, lo) for p in poly] + [place(p, hi) for p in poly]
    faces = [list(range(n, 2 * n)), list(range(n - 1, -1, -1))]
    faces += [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
    return verts, faces


def box(x0, x1, y0, y1, z0, z1):
    return prism([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1)


def cylinder(cx, cy, r, z0, z1, sides=32):
    poly = [(cx + r * math.cos(2 * math.pi * i / sides), cy + r * math.sin(2 * math.pi * i / sides))
            for i in range(sides)]
    return prism(poly, z0, z1)


class StepWriter:
    def __init__(self):
        self.lines = []

    def add(self, text):
        self.lines.append(text)
        return len(self.lines)

    def point(self, p):
        return self.add(f"CARTESIAN_POINT('',({vec(p)}))")

    def direction(self, d):
        return self.add(f"DIRECTION('',({vec(d)}))")

    def solid(self, name, verts, faces):
        vids = [self.add(f"VERTEX_POINT('',#{self.point(v)})") for v in verts]
        edges = {}

        def edge(a, b):
            key = (min(a, b), max(a, b))
            if key not in edges:
                s, e = key
                d = sub(verts[e], verts[s])
                length = math.sqrt(sum(c * c for c in d))
                start = self.point(verts[s])
                vector = self.add(f"VECTOR('',#{self.direction(unit(d))},{num(length)})")
                line = self.add(f"LINE('',#{start},#{vector})")
                edges[key] = self.add(f"EDGE_CURVE('',#{vids[s]},#{vids[e]},#{line},.T.)")
            return edges[key], a < b

        face_ids = []
        for f in faces:
            oriented = []
            for i, a in enumerate(f):
                curve, forward = edge(a, f[(i + 1) % len(f)])
                oriented.append(self.add(f"ORIENTED_EDGE('',*,*,#{curve},{'.T.' if forward else '.F.'})"))
            loop = self.add("EDGE_LOOP('',(" + ",".join(f"#{o}" for o in oriented) + "))")
            bound = self.add(f"FACE_OUTER_BOUND('',#{loop},.T.)")
            pts = [verts[i] for i in f]
            axis = self.add(f"AXIS2_PLACEMENT_3D('',#{self.point(pts[0])},#{self.direction(newell(pts))},"
                            f"#{self.direction(unit(sub(pts[1], pts[0])))})")
            plane = self.add(f"PLANE('',#{axis})")
            face_ids.append(self.add(f"ADVANCED_FACE('',(#{bound}),#{plane},.T.)"))
        shell = self.add("CLOSED_SHELL('',(" + ",".join(f"#{i}" for i in face_ids) + "))")
        return self.add(f"MANIFOLD_SOLID_BREP('{name}',#{shell})")

    def colour(self, item, rgb):
        c = self.add(f"COLOUR_RGB('',{vec(rgb)})")
        fill = self.add(f"FILL_AREA_STYLE_COLOUR('',#{c})")
        area = self.add(f"FILL_AREA_STYLE('',(#{fill}))")
        surf = self.add(f"SURFACE_STYLE_FILL_AREA(#{area})")
        side = self.add(f"SURFACE_SIDE_STYLE('',(#{surf}))")
        usage = self.add(f"SURFACE_STYLE_USAGE(.BOTH.,#{side})")
        style = self.add(f"PRESENTATION_STYLE_ASSIGNMENT((#{usage}))")
        return self.add(f"STYLED_ITEM('color',(#{style}),#{item})")


def parts():
    """(name, colour, (verts, faces)) for every solid, in model coordinates (mm)."""
    out = [("module board", BLUE, box(-2, 41, -18, 2, HEADER_Z, TOP))]

    # regulator, TO-263-5, leads towards the edge with the IN and OUT pins (+y)
    cx, cy = 25.5, -10.0
    out.append(("regulator body", BLACK, box(cx - 5, cx + 5, cy - 4.625, cy + 4.625, TOP, TOP + 4.4)))
    out.append(("regulator tab", METAL, box(cx - 5, cx + 5, cy - 5.625, cy - 4.625, TOP, TOP + 1.3)))
    lead = [(cy + 4.625, TOP + 1.5), (cy + 5.6, TOP + 1.5), (cy + 5.6, TOP), (cy + 9.325, TOP),
            (cy + 9.325, TOP + 0.5), (cy + 6.1, TOP + 0.5), (cy + 6.1, TOP + 2.0), (cy + 4.625, TOP + 2.0)]
    for k in range(-2, 3):
        x = cx + 1.7 * k
        out.append((f"regulator lead {k + 3}", METAL, prism(lead, x - 0.4, x + 0.4, axis="x")))

    # inductor, between the IN pins and the regulator
    out.append(("inductor", DARK, cylinder(12.5, -9.5, 5.0, TOP, TOP + 5.4)))
    return out


def main():
    w = StepWriter()
    w.add("APPLICATION_PROTOCOL_DEFINITION('international standard','automotive_design',2000,#2)")
    w.add("APPLICATION_CONTEXT('core data for automotive mechanical design processes')")
    w.add("SHAPE_DEFINITION_REPRESENTATION(#4,#10)")
    w.add("PRODUCT_DEFINITION_SHAPE('','',#5)")
    w.add("PRODUCT_DEFINITION('design','',#6,#9)")
    w.add("PRODUCT_DEFINITION_FORMATION('','',#7)")
    w.add("PRODUCT('DC-DC_Module_43x20mm','DC-DC_Module_43x20mm','',(#8))")
    w.add("PRODUCT_CONTEXT('',#2,'mechanical')")
    w.add("PRODUCT_DEFINITION_CONTEXT('part definition',#2,'design')")
    rep = w.add(None)                     # #10, filled in below
    ctx = w.add("( GEOMETRIC_REPRESENTATION_CONTEXT(3) GLOBAL_UNCERTAINTY_ASSIGNED_CONTEXT((#15)) "
                "GLOBAL_UNIT_ASSIGNED_CONTEXT((#12,#13,#14)) REPRESENTATION_CONTEXT('Context #1',"
                "'3D Context with UNIT and UNCERTAINTY') )")
    w.add("( LENGTH_UNIT() NAMED_UNIT(*) SI_UNIT(.MILLI.,.METRE.) )")
    w.add("( NAMED_UNIT(*) PLANE_ANGLE_UNIT() SI_UNIT($,.RADIAN.) )")
    w.add("( NAMED_UNIT(*) SI_UNIT($,.STERADIAN.) SOLID_ANGLE_UNIT() )")
    w.add("UNCERTAINTY_MEASURE_WITH_UNIT(LENGTH_MEASURE(1.E-07),#12,'distance_accuracy_value',"
          "'confusion accuracy')")
    w.add("PRODUCT_RELATED_PRODUCT_CATEGORY('part',$,(#7))")
    origin = w.add(f"AXIS2_PLACEMENT_3D('',#{w.point((0, 0, 0))},#{w.direction((0, 0, 1))},"
                   f"#{w.direction((1, 0, 0))})")

    solids, styles = [], []
    for name, rgb, (verts, faces) in parts():
        s = w.solid(name, verts, faces)
        solids.append(s)
        styles.append(w.colour(s, rgb))
    w.lines[rep - 1] = ("ADVANCED_BREP_SHAPE_REPRESENTATION('',(" +
                        ",".join(f"#{i}" for i in [origin] + solids) + f"),#{ctx})")
    w.add("MECHANICAL_DESIGN_GEOMETRIC_PRESENTATION_REPRESENTATION('',(" +
          ",".join(f"#{i}" for i in styles) + f"),#{ctx})")

    text = ["ISO-10303-21;", "HEADER;",
            "FILE_DESCRIPTION(('Simplified model of the Power board DC-DC converter modules, "
            "written by tools/make_dcdc_model.py'),'2;1');",
            f"FILE_NAME('{OUT.name}','',('VVS Ballers'),(''),'make_dcdc_model.py','','');",
            "FILE_SCHEMA(('AUTOMOTIVE_DESIGN { 1 0 10303 214 1 1 1 1 }'));", "ENDSEC;", "DATA;"]
    text += [f"#{i} = {line};" for i, line in enumerate(w.lines, 1)]
    text += ["ENDSEC;", "END-ISO-10303-21;", ""]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", encoding="ascii", newline="\n") as fh:
        fh.write("\n".join(text))
    print(f"{OUT.relative_to(REPO).as_posix()}: {len(solids)} solids, {len(w.lines)} entities")


if __name__ == "__main__":
    main()
