"""Industrial Deskware: editable millimetre-scale CadQuery 2.7 solids.

The JSON in each variant directory is part of the authoritative source.
Every returned part is a separate printable solid, with its bed at Z=0.
Export through python tools/fabrication.py generate --family industrial-deskware.
"""
from __future__ import annotations

import math
from pathlib import Path

import cadquery as cq
from shapely.affinity import translate
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient

VARIANTS = (
    "reactor-cup", "outrigger-tool-dock", "service-tray", "cartridge-station",
    "reactor-cup-clean", "fit-coupons", "bore-coupon", "section-coupon",
)
PRODUCTS = VARIANTS[:4]
HERE = Path(__file__).resolve().parent


def require(ok, message):
    if not ok:
        raise ValueError(message)


def hex_points(af, phase=30):
    radius = af / math.sqrt(3)
    return [(radius * math.cos(math.radians(phase + i * 60)),
             radius * math.sin(math.radians(phase + i * 60))) for i in range(6)]


def faceted_rectangle(width, depth, corners):
    """CCW footprint; chamfers in BL, BR, TR, TL order."""
    a, b = width / 2, depth / 2
    bl, br, tr, tl = corners
    require(min(corners) > 0 and max(corners) < min(width, depth) / 2,
            "Corner cuts must be positive and smaller than half the footprint")
    return [(-a + bl, -b), (a - br, -b), (a, -b + br),
            (a, b - tr), (a - tr, b), (-a + tl, b),
            (-a, b - tl), (-a, -b + bl)]


def offset_profile(points, distance):
    """True mitred offset, including keyed diagonal corners.

    Keep winding and vertex phase consistent between loft sections.
    """
    polygon = orient(Polygon(points).buffer(distance, join_style="mitre"), sign=1.0)
    require(polygon.geom_type == "Polygon" and polygon.is_valid and not polygon.is_empty,
            "The requested offset collapses the footprint")
    result = list(polygon.exterior.coords)[:-1]
    first = min(range(len(result)),
                key=lambda i: (result[i][0]-points[0][0])**2 + (result[i][1]-points[0][1])**2)
    return result[first:] + result[:first]


def wire(points, z=0):
    return cq.Workplane("XY", origin=(0, 0, z)).polyline(points).close().val()


def prism(points, height, z=0):
    return cq.Solid.extrudeLinear(wire(points, z), [], cq.Vector(0, 0, height))


def loft_profiles(sections):
    return cq.Solid.makeLoft([wire(points, z) for z, points in sections], ruled=True)


def hex_loft(sections):
    return loft_profiles([(z, hex_points(af)) for z, af in sections])


def box(w, d, h, z=0, x=0, y=0):
    return cq.Workplane("XY").box(w, d, h, centered=(True, True, False)).val().translate((x, y, z))


def radial_prism(points_rz, width, angle):
    value = cq.Workplane("XZ").polyline(points_rz).close().extrude(width).val()
    return value.translate((0, width / 2, 0)).rotate((0, 0, 0), (0, 0, 1), angle)


def fuse(shapes):
    result = shapes[0]
    for value in shapes[1:]:
        result = result.fuse(value)
    return result.clean()


def _part(name, shape, purpose, **metadata):
    return {
        "name": name, "shape": shape.clean(),
        "metadata": {
            "purpose": purpose,
            "print_orientation": "As exported: flat foot/base at Z=0; +Z upward",
            "supports": "Not intended; inspect the actual slice before printing",
            "nozzle_start_mm": 0.6, "layer_start_mm": 0.24,
            "physical_status": "Unprinted; fit, loaded stability and printed strength provisional",
            **metadata,
        },
    }


def _cup(p):
    h, af0, af1 = p["height"], p["body_base_af"], p["body_top_af"]
    foot, floor, wall = p["foot_af"], p["floor"], p["wall"]
    shoulder, ribbed = p["foot_shoulder_z"], p["ribbed"]
    require(h >= 60 and af0 >= af1 >= 40,
            "Cup requires a 60+ mm height and an inward-tapering usable well")
    require(foot >= af0 + 8 and 3 <= floor <= shoulder - 1,
            "Cup foot/floor cannot disappear or project beyond the shoulder")
    require(wall >= 3.2 and 0 <= p["mouth_lead"] <= wall - 2.4,
            "Cup mouth must retain a minimum 2.4 mm radial design wall")
    require(6 <= shoulder <= 14 and p["rib_width"] >= 6,
            "Cup shoulder and structural ribs are outside the admitted range")
    require(0 <= p["rib_projection"] <= 5 and p["belt_projection"] <= p["belt_ramp"],
            "Belt/rib growth would require an unqualified overhang")
    require(af1 > 2 * wall + 25, "Well too small for the declared pencil/tool function")

    def outer_af(z):
        return af0 + (af1 - af0) * (z - shoulder) / (h - shoulder)

    chunks = [hex_loft([(0, foot), (3, foot), (shoulder, af0)]),
              hex_loft([(shoulder - 1, outer_af(shoulder - 1)), (h, af1)])]
    if ribbed:
        for angle in range(0, 360, 60):
            sections = []
            for z, outer in [(3, foot / 2 - 0.5),
                             (shoulder + 2, outer_af(shoulder + 2) / 2 + p["rib_projection"]),
                             (h - 12, outer_af(h - 12) / 2 + p["rib_projection"]),
                             (h - 4, af1 / 2 + p["belt_projection"] - 0.1)]:
                inner, half = outer_af(z) / 2 - 1.0, p["rib_width"] / 2
                sections.append((z, [(inner, -half), (outer, -half),
                                     (outer, half), (inner, half)]))
            chunks.append(loft_profiles(sections).rotate((0, 0, 0), (0, 0, 1), angle))
        bz, ramp, reach = p["belt_z"], p["belt_ramp"], p["belt_projection"]
        chunks.append(hex_loft([(bz, outer_af(bz)),
                                (bz + ramp, outer_af(bz + ramp) + 2 * reach),
                                (bz + ramp + 2.4, outer_af(bz + ramp + 2.4) + 2 * reach),
                                (bz + 2 * ramp + 2.4, outer_af(bz + 2 * ramp + 2.4))]))
        chunks.append(hex_loft([(h - 8, outer_af(h - 8)),
                                (h - 4, af1 + 2 * reach), (h, af1 + 2 * reach)]))
    body = fuse(chunks)
    lead = p["mouth_lead"]
    cavity = hex_loft([(floor, outer_af(floor) - 2 * wall),
                       (h - lead, outer_af(h - lead) - 2 * wall),
                       (h, af1 - 2 * wall + 2 * lead),
                       (h + 1, af1 - 2 * wall + 2 * lead)])
    return _part("reactor-cup" if ribbed else "reactor-cup-clean", body.cut(cavity),
                 "Tapered, six-facet upright storage for pens, markers and light hand tools",
                 design_class="product" if ribbed else "clean_surface_alternative",
                 colour="#d88138", floor_design_mm=floor, wall_design_mm=wall,
                 insertion="Open central well; cap sharp points or use a removable liner",
                 loading_assumptions={"total_contents_g": 350, "maximum_tool_length_mm": 200,
                                      "placement": "Contents distributed around the central well"})


def _tube_axis(p, index):
    angle, tilt = math.radians(index * 60), math.radians(p["tilts"][index])
    axis = cq.Vector(math.sin(tilt) * math.cos(angle), math.sin(tilt) * math.sin(angle), math.cos(tilt))
    radial = cq.Vector(math.cos(tilt) * math.cos(angle), math.cos(tilt) * math.sin(angle), -math.sin(tilt))
    origin = cq.Vector(p["axis_radius"] * math.cos(angle), p["axis_radius"] * math.sin(angle), p["floor"])
    return origin, axis, radial


def _ellipse_at_height(p, index, z, radius):
    angle, tilt = math.radians(index * 60), math.radians(p["tilts"][index])
    r = p["axis_radius"] + (z - p["floor"]) * math.tan(tilt)
    plane = cq.Plane(origin=(r * math.cos(angle), r * math.sin(angle), z),
                     xDir=(math.cos(angle), math.sin(angle), 0), normal=(0, 0, 1))
    return cq.Workplane(plane).ellipse(radius / math.cos(tilt), radius).val()


def _dock(p):
    floor, height, wall = p["floor"], p["height"], p["tube_wall"]
    require(len(p["bore_diameters"]) == len(p["tilts"]) == 6,
            "The radial dock has six deliberately paired stations")
    require(all(8 <= d <= 18 for d in p["bore_diameters"]), "Tool bore diameters must be 8–18 mm")
    require(all(10 <= a <= 30 for a in p["tilts"]), "Dock tilt must be 10–30 degrees from vertical")
    require(p["bore_diameters"][:3] == p["bore_diameters"][3:] and p["tilts"][:3] == p["tilts"][3:],
            "Keep opposite tube dimensions paired for empty-part balance")
    require(wall >= 3.6 and 0 <= p["mouth_lead"] <= wall - 2.8,
            "Tube mouths must retain at least 2.8 mm design wall after lead-in")
    require(floor >= 4.8 and 45 <= height <= 85 and p["central_height"] < height - 8,
            "Floor/height do not fit the admitted low dock architecture")
    require(p["central_outer_af"] - p["central_inner_af"] >= 7.2,
            "Central well walls must be at least 3.6 mm")
    require(p["rib_width"] >= 6 and p["axis_radius"] >= 30,
            "Radial structural webs or central well clearance are too small")
    for diameter, angle in zip(p["bore_diameters"], p["tilts"]):
        theta = math.radians(angle)
        gap = p["axis_radius"] - diameter / (2 * math.cos(theta)) - p["central_inner_af"] / 2
        require(gap >= 3.6, "Bore projects too close to the central cavity at its floor")
        tip = (p["axis_radius"] + (height - floor) * math.tan(theta)
               + (diameter + 2 * wall) / (math.sqrt(3) * math.cos(theta)))
        require(tip <= p["foot_af"] / 2 + 1.0,
                "Tube envelope outgrows the intended foot support envelope")
    foot = hex_loft([(0, p["foot_af"]), (3.2, p["foot_af"]),
                     (floor, p["foot_af"] - 2 * (floor - 3.2))])
    central = hex_loft([(floor - 1, p["central_outer_af"]),
                        (p["central_height"] - 3, p["central_outer_af"]),
                        (p["central_height"] - 1.6, p["central_outer_af"] + 2.4),
                        (p["central_height"], p["central_outer_af"] + 2.4)])
    solids, cutters = [foot, central], []
    clip = box(400, 400, height - floor + 1.2, z=floor - 1.2)
    cut_clip = box(400, 400, height + 20, z=floor)
    for index, diameter in enumerate(p["bore_diameters"]):
        origin, axis, radial = _tube_axis(p, index)
        start = origin - axis * 35
        plane = cq.Plane(origin=start, xDir=radial, normal=axis)
        outer = cq.Workplane(plane).polyline(hex_points(diameter + 2 * wall)).close().extrude(180).val()
        solids.append(outer.intersect(clip))
        rtop = p["axis_radius"] + (height - floor) * math.tan(math.radians(p["tilts"][index]))
        solids.append(radial_prism([(18, floor - 0.4), (rtop - 6, floor - 0.4),
                                     (rtop - 14, 24), (22, p["central_height"] - 4)],
                                    p["rib_width"], index * 60))
        cutter = cq.Solid.makeCylinder(diameter / 2, 180, start, axis).intersect(cut_clip)
        mouth = cq.Solid.makeLoft([
            _ellipse_at_height(p, index, height - p["mouth_height"], diameter / 2),
            _ellipse_at_height(p, index, height, diameter / 2 + p["mouth_lead"]),
            _ellipse_at_height(p, index, height + 1, diameter / 2 + p["mouth_lead"]),
        ], ruled=True)
        cutters.append(cutter.fuse(mouth))
    cutters.append(hex_loft([(floor, p["central_inner_af"]),
                             (p["central_height"] - 0.6, p["central_inner_af"]),
                             (p["central_height"], p["central_inner_af"] + 1.2),
                             (height + 4, p["central_inner_af"] + 1.2)]))
    body = fuse(solids)
    for cutter in cutters:
        body = body.cut(cutter)
    return _part("outrigger-tool-dock", body,
                 "Six inclined, buttressed tool tubes around an independent open central well",
                 design_class="product", colour="#527e8b", floor_design_mm=floor,
                 wall_design_mm=wall, bores_mm=p["bore_diameters"], tilt_degrees=p["tilts"],
                 insertion="Insert along outward-splayed tube axes; central well is independently accessible",
                 loading_assumptions={"tool_mass_each_g": 100, "maximum_tool_length_mm": 180,
                                      "placement": "Opposite pairs; do not lever handles against mouths"})


def _tray(p):
    w, d, h, floor = p["width"], p["depth"], p["height"], p["floor"]
    require(w >= 180 and d >= 120 and 22 <= h <= 35, "Service tray envelope outside the admitted layout range")
    require(floor >= 4 and p["scoop_rise"] >= p["scoop_run"] >= 4,
            "Service tray needs a substantial floor and rising scoop bevels")
    require(p["front_pitch"] - p["front_bay_width"] >= 5,
            "Front dividers need at least 5 mm before exported-geometry inspection")
    outer = faceted_rectangle(w, d, [p["corner"]] * 4)
    side, top = offset_profile(outer, -2.0), offset_profile(outer, -2.8)
    body = loft_profiles([(0, outer), (3.2, outer), (5.2, side), (h - 0.8, side), (h, top)])
    bays = [(i * p["front_pitch"], p["front_y"], p["front_bay_width"], p["front_bay_depth"])
            for i in (-1, 0, 1)]
    bays.append((0, p["rear_y"], p["rear_bay_width"], p["rear_bay_depth"]))
    for x, y, bw, bd in bays:
        top_poly = faceted_rectangle(bw, bd, [4] * 4)
        bottom_poly = offset_profile(top_poly, -p["scoop_run"])
        require(Polygon(top).contains(translate(Polygon(top_poly).buffer(3.0), xoff=x, yoff=y)),
                "Complete service-tray cavity would come within 3 mm of the outer rim")
        cutter = loft_profiles([(floor, bottom_poly), (floor + p["scoop_rise"], top_poly),
                                (h + 1, top_poly)]).translate((x, y, 0))
        body = body.cut(cutter)
    require(p["finger_radius"] <= 12 and p["finger_centre_z"] - p["finger_radius"] >= floor + 10,
            "Finger recess would remove too much retaining wall")
    for i in (-1, 0, 1):
        notch = cq.Solid.makeCylinder(p["finger_radius"], 20,
                                     cq.Vector(i * p["front_pitch"], -d / 2 - 3, p["finger_centre_z"]),
                                     cq.Vector(0, 1, 0))
        body = body.cut(notch)
    return _part("service-tray", body,
                 "Three fastener scoop bays and a rear long-parts channel with open finger scallops",
                 design_class="product", colour="#c2753e", floor_design_mm=floor,
                 cavity_design_mm=[{"x": x, "y": y, "width": bw, "depth": bd} for x, y, bw, bd in bays],
                 insertion="Open top; finger scallops at front; keep sharp points within the rear channel",
                 loading_assumptions={"contents_g": 700, "placement": "Desktop only; carry level from underneath"})


def _cassette_shape(p, layout):
    shape = faceted_rectangle(p["cartridge_width"], p["cartridge_depth"], p["key_corners"])
    inner = offset_profile(shape, -p["cartridge_wall"])
    h, floor, lip = p["cartridge_height"], p["cartridge_floor"], p["lip_projection"]
    body = loft_profiles([(0, offset_profile(shape, -0.5)), (0.6, shape),
                           (h - lip - 1.8, shape), (h - 1.8, offset_profile(shape, lip)),
                           (h, offset_profile(shape, lip))])
    cavity = loft_profiles([(floor, offset_profile(inner, -2.4)),
                             (floor + 2.4, inner), (h + 1, inner)])
    body = body.cut(cavity)
    divider, outline_clip = p["divider"], prism(shape, h, 0)
    if layout == "tri-bay":
        for y in (-p["divider_pitch"] / 2, p["divider_pitch"] / 2):
            body = body.fuse(box(p["cartridge_width"] + 2, divider, h - floor, floor, y=y).intersect(outline_clip))
    else:
        x = p["long_channel_divider_x"]
        body = body.fuse(box(divider, p["cartridge_depth"] + 2, h - floor, floor, x=x).intersect(outline_clip))
        width = p["cartridge_width"] / 2 - x
        body = body.fuse(box(width, divider, h - floor, floor, x=x + width / 2).intersect(outline_clip))
    # Preserve the entire flat label area, then close the shallow recess with
    # a supported ramp. The former abrupt 0.6-mm roof generated a 22.84-mm-tall
    # support structure in the actual PrusaSlicer automatic-support probe.
    front = -p["cartridge_depth"] / 2
    z0 = p["label_bottom"]
    z1 = z0 + p["label_flat_height"]
    z2 = z1 + p["label_roof_rise"]
    profile = [(front - 1.4, z0), (front + p["label_depth"], z0),
               (front + p["label_depth"], z1), (front, z2), (front - 1.4, z2)]
    label = (cq.Workplane("YZ", origin=(-p["label_width"] / 2, 0, 0))
             .polyline(profile).close().extrude(p["label_width"]).val())
    return body.cut(label).clean()


def _station(p):
    require(p["cartridge_wall"] >= 3.2 and p["cartridge_floor"] >= 3.6 and p["divider"] >= 3.6,
            "Cartridges need 3.2 mm walls, 3.6 mm floors and dividers")
    require(0.25 <= p["clearance_per_side"] <= 0.8,
            "Qualify fits with the coupon; admitted clearance is 0.25–0.8 mm per side")
    require(p["receiver_floor"] >= 4.8 and 10 <= p["receiver_height"] <= 14,
            "Receiver floor/height outside the supported architecture")
    require(p["lip_projection"] <= 1.8 and p["cartridge_height"] >= 28,
            "Cartridge lip or height would alter support-free grip geometry")
    require(0 < p["label_depth"] <= p["cartridge_wall"] - 2.4,
            "Label recess must retain at least 2.4 mm of structural wall")
    require(p["label_roof_rise"] >= 2 * p["label_depth"],
            "Label roof must close gradually, at no more than 26.6 degrees from vertical")
    require(8 <= p["label_width"] <= p["cartridge_width"] - 2 * max(p["key_corners"][:2]) - 2 * p["cartridge_wall"],
            "Label panel would crowd the cartridge's faceted corners")
    require(p["label_flat_height"] >= 4 and p["label_bottom"] >= p["cartridge_floor"] + 2.4,
            "Label panel must remain useful and clear of the structural floor")
    require(p["label_bottom"] + p["label_flat_height"] + p["label_roof_rise"] + 1.2 <= p["cartridge_height"] - p["lip_projection"] - 1.8,
            "Label roof needs clearance below the separate lift-lip transition")
    require(p["pitch"] - p["cartridge_width"] - 2 * (p["clearance_per_side"] + p["receiver_lead"]) >= 3.6,
            "Receiver middle divider too small after both complete mouth lead-ins")
    outer = faceted_rectangle(p["receiver_width"], p["receiver_depth"], [8] * 4)
    h = p["receiver_height"]
    receiver = loft_profiles([(0, outer), (3.2, outer), (5.2, offset_profile(outer, -1)),
                               (h, offset_profile(outer, -1))])
    cartridge = faceted_rectangle(p["cartridge_width"], p["cartridge_depth"], p["key_corners"])
    slot = offset_profile(cartridge, p["clearance_per_side"])
    mouth = offset_profile(cartridge, p["clearance_per_side"] + p["receiver_lead"])
    for x in (-p["pitch"] / 2, p["pitch"] / 2):
        cutter = loft_profiles([(p["receiver_floor"], slot), (h - 0.8, slot),
                                 (h, mouth), (h + 1, mouth)]).translate((x, 0, 0))
        receiver = receiver.cut(cutter)
        notch = cq.Solid.makeCylinder(14, 20,
                                     cq.Vector(x, -p["receiver_depth"] / 2 - 3, 20), cq.Vector(0, 1, 0))
        receiver = receiver.cut(notch)
    parts = [_part("cartridge-receiver", receiver,
                   "Low stable receiver with two keyed vertical-lift sockets and finger scoops",
                   design_class="product_assembly_base", colour="#476875",
                   floor_design_mm=p["receiver_floor"],
                   assembly={"role": "receiver", "translation_mm": [0, 0, 0]},
                   clearance_design_mm_per_side=p["clearance_per_side"],
                   loading_assumptions={"contents_g": 600, "placement": "Desktop; lift cartridges separately"})]
    for layout, x, colour in [("tri-bay", -p["pitch"] / 2, "#d1803d"),
                              ("long-parts", p["pitch"] / 2, "#7696a2")]:
        parts.append(_part("cartridge-" + layout, _cassette_shape(p, layout),
                           "Removable small-parts cartridge" if layout == "tri-bay" else
                           "Removable long-tool/parts cartridge with two accessory bays",
                           design_class="product_assembly_module", colour=colour,
                           floor_design_mm=p["cartridge_floor"], wall_design_mm=p["cartridge_wall"],
                           assembly={"role": "cartridge", "translation_mm": [x, 0, p["receiver_floor"]]},
                           insertion="Vertical lift; large clipped corner faces the rear-right of its socket",
                           loading_assumptions={"contents_g": 300,
                                                "placement": "No clamping or snap-fit; support loaded cartridge underneath"}))
    return parts


def _fit_coupons(p):
    require(p["floor"] >= 3.6 and p["plug_width"] >= 20 and p["plug_depth"] >= 20,
            "Fit coupon cannot resolve useful keyed fit at this size")
    require(p["clearances"] == sorted(p["clearances"]) and min(p["clearances"]) >= 0.1,
            "Coupon clearances must be positive and ordered left to right")
    prof = faceted_rectangle(p["plug_width"], p["plug_depth"], [3, 3, 8, 3])
    plate = prism(faceted_rectangle(p["width"], p["depth"], [4] * 4), p["height"])
    for x, clearance in zip((-p["pitch"], 0, p["pitch"]), p["clearances"]):
        plate = plate.cut(prism(offset_profile(prof, clearance), p["height"],
                                p["floor"]).translate((x, 0, 0)))
    plug = loft_profiles([(0, offset_profile(prof, -0.5)), (0.6, prof), (p["plug_height"], prof)])
    plug = plug.fuse(box(14, 9, 10, p["plug_height"] - 0.5))
    return [_part("keyed-fit-sockets", plate,
                  "Three complete keyed-corner fits, left-to-right increasing XY clearance",
                  design_class="coupon", clearances_mm_per_side=p["clearances"], colour="#71909c"),
            _part("keyed-fit-plug", plug, "Reusable keyed insert for the cartridge clearance coupon",
                  design_class="coupon", colour="#d08542")]


def _bore_coupon(p):
    require(p["floor"] >= 4.8 and p["height"] >= 30 and 10 <= p["tilt"] <= 30,
            "Bore coupon must retain the dock's supported floor and tilted wall")
    body = prism(faceted_rectangle(p["width"], p["depth"], [4] * 4), p["height"])
    theta = math.radians(p["tilt"])
    direction = cq.Vector(math.sin(theta), 0, math.cos(theta))
    clip = box(200, 200, p["height"] + 10, p["floor"])
    for y, diameter in zip((-p["pitch"], 0, p["pitch"]), p["bore_diameters"]):
        origin = cq.Vector(p["floor_axis_x"], y, p["floor"])
        bore = cq.Solid.makeCylinder(diameter / 2, 100,
                                    origin - direction * 20, direction).intersect(clip)
        body = body.cut(bore)
    return [_part("inclined-bore-coupon", body,
                  "Three tilted round fits with the same horizontal floor construction as the dock",
                  design_class="coupon", bore_diameters_mm=p["bore_diameters"],
                  tilt_degrees=p["tilt"], colour="#6b8997")]


def _section_coupon(p):
    full = _dock(p["dock"])["shape"]
    crop = box(p["crop_x_max"] - p["crop_x_min"], p["crop_width"],
               p["dock"]["height"] + 1, x=(p["crop_x_max"] + p["crop_x_min"]) / 2)
    cut = full.intersect(crop).translate((-p["crop_x_min"], 0, 0))
    return [_part("dock-critical-section", cut,
                  "Literal crop through one final barrel, radial buttress, central wall and floor",
                  design_class="coupon", colour="#73949e",
                  use="Print before the full dock; inspect mouth perimeters, floor and well separation")]


def build(variant: str, params: dict) -> list[dict]:
    require(variant in VARIANTS, f"Unknown Industrial Deskware variant: {variant}")
    if variant in ("reactor-cup", "reactor-cup-clean"):
        return [_cup(params)]
    if variant == "outrigger-tool-dock":
        return [_dock(params)]
    if variant == "service-tray":
        return [_tray(params)]
    if variant == "cartridge-station":
        return _station(params)
    if variant == "fit-coupons":
        return _fit_coupons(params)
    if variant == "bore-coupon":
        return _bore_coupon(params)
    return _section_coupon(params)


def validate_exports(variant: str, params: dict, directory: Path) -> dict:
    import importlib.util
    spec = importlib.util.spec_from_file_location("industrial_deskware_validate", HERE / "validate.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.validate(variant, params, directory)
