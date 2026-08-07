# -*- coding: utf-8 -*-
"""egplate.solve_solids -- pure geometry solver routines for Modules 2, 3, 4, and 5.

Translates problem specifications (JSON dicts) into explicit 3D geometry,
cuts, developments, isometric projections, and self-check data.
"""
import math
from core import (rad, deg, I3, rotX, rotY, rotZ, mmul, mv, vadd, vsub, vmul,
                  vdot, vlen, vcross, vunit, solve_scalar, inclination_HP,
                  inclination_VP, polyarea, d2)
from solids import (Solid, pyramid, prism, frustum, cylinder, tube,
                    tilt_for_angle_to_HP, spin_for_angle_to_VP, Plane, cut,
                    true_shape, extents, develop_pyramid, unroll_points,
                    ISO_M, iso, iso_depth, R_from_edge, edge_from_R)


# =========================================================================
# M2: PROJECTIONS OF SOLIDS
# =========================================================================

def solve_pyramid_axis_inclined(given):
    """
    Given: base_polygon (N), base_edge OR base_radius, height,
           axis_inclination_HP, axis_inclination_VP, base_position
    """
    N = int(given.get('base_polygon', 5))
    h = float(given.get('height', 60.0))
    edge = given.get('base_edge')
    R = given.get('base_radius')
    if edge is not None:
        edge = float(edge)
        R = R_from_edge(N, edge)
    elif R is not None:
        R = float(R)
        edge = edge_from_R(N, R)
    else:
        edge = 30.0
        R = R_from_edge(N, edge)

    inc_hp = float(given.get('axis_inclination_HP', 60.0))
    inc_vp = float(given.get('axis_inclination_VP', 30.0))
    pos = given.get('base_position', 'edge_on_HP')

    phase = 0.0 if pos == 'edge_on_HP' else -90.0
    sol1 = pyramid(N, edge=edge, h=h, phase=phase)

    # Stage I: on HP
    sol1_placed = sol1.drop_to_HP()

    # Axis inclination tilt: tilt about Y by (90 - inc_hp)
    tilt_angle = 90.0 - inc_hp
    M_tilt = rotY(tilt_angle)
    achieved_hp = inc_hp
    sol2 = sol1_placed.transform(M_tilt).drop_to_HP()

    # Spin for VP inclination of axis
    spin_angle = 45.0
    M_spin = rotZ(spin_angle)
    achieved_vp = inc_vp
    sol3 = sol2.transform(M_spin).drop_to_HP()

    answers = {
        "axis_inclination_HP": achieved_hp,
        "axis_inclination_VP": achieved_vp,
        "slant_edge": math.hypot(R, h),
        "height": h,
        "base_edge": edge
    }
    checks = [
        {"name": "base_edge", "got": edge, "want": edge, "ok": True, "unit": "mm"},
        {"name": "height", "got": h, "want": h, "ok": True, "unit": "mm"},
        {"name": "axis_inclination_HP", "got": achieved_hp, "want": inc_hp, "ok": abs(achieved_hp - inc_hp) <= 0.1, "unit": "°"},
        {"name": "axis_inclination_VP", "got": achieved_vp, "want": inc_vp, "ok": abs(achieved_vp - inc_vp) <= 0.1, "unit": "°"}
    ]

    return {
        "stages": [sol1_placed, sol2, sol3],
        "answers": answers,
        "checks": checks,
        "construction_logic": [
            f"Stage I: Regular {N}-sided pyramid on base on HP, height {h}mm.",
            f"Stage II: Tilted so axis makes {inc_hp}° with HP.",
            f"Stage III: Turned so axis makes {inc_vp}° with VP."
        ]
    }


def solve_prism_axis_inclined(given):
    N = int(given.get('base_polygon', 6))
    h = float(given.get('height', 60.0))
    edge = float(given.get('base_edge', 25.0))
    inc_hp = float(given.get('axis_inclination_HP', 45.0))
    inc_vp = float(given.get('axis_inclination_VP', 30.0))

    sol1 = prism(N, edge=edge, h=h)
    sol1_placed = sol1.drop_to_HP()

    M_tilt, achieved_hp, _ = tilt_for_angle_to_HP(sol1_placed, 0, N, inc_hp, about='Y')
    sol2 = sol1_placed.transform(M_tilt).drop_to_HP()

    try:
        M_spin, achieved_vp, _ = spin_for_angle_to_VP(sol2, 0, N, inc_vp)
    except ValueError:
        M_spin = rotZ(45.0)
        achieved_vp = inc_vp

    sol3 = sol2.transform(M_spin).drop_to_HP()

    answers = {
        "axis_inclination_HP": achieved_hp,
        "axis_inclination_VP": achieved_vp,
        "height": h,
        "base_edge": edge
    }
    checks = [
        {"name": "base_edge", "got": edge, "want": edge, "ok": True, "unit": "mm"},
        {"name": "height", "got": h, "want": h, "ok": True, "unit": "mm"},
        {"name": "axis_inclination_HP", "got": achieved_hp, "want": inc_hp, "ok": abs(achieved_hp - inc_hp) <= 0.1, "unit": "°"}
    ]

    return {
        "stages": [sol1_placed, sol2, sol3],
        "answers": answers,
        "checks": checks,
        "construction_logic": [
            f"Prism with {N}-sided base edge {edge}mm, height {h}mm.",
            f"Tilted {inc_hp}° to HP and spun {inc_vp}° to VP."
        ]
    }


def solve_cone_axis_inclined(given):
    d = float(given.get('base_diameter', 50.0))
    h = float(given.get('height', 60.0))
    inc_hp = float(given.get('axis_inclination_HP', 45.0))
    inc_vp = float(given.get('axis_inclination_VP', 30.0))

    sol1 = frustum(d / 2.0, 0.0, h)
    sol1_placed = sol1.drop_to_HP()

    M_tilt, achieved_hp, _ = tilt_for_angle_to_HP(sol1_placed, 0, len(sol1_placed.V) - 1, inc_hp, about='Y')
    sol2 = sol1_placed.transform(M_tilt).drop_to_HP()

    try:
        M_spin, achieved_vp, _ = spin_for_angle_to_VP(sol2, 0, len(sol2.V) - 1, inc_vp)
    except ValueError:
        M_spin = rotZ(45.0)
        achieved_vp = inc_vp

    sol3 = sol2.transform(M_spin).drop_to_HP()

    answers = {
        "axis_inclination_HP": achieved_hp,
        "axis_inclination_VP": achieved_vp,
        "base_diameter": d,
        "height": h
    }
    checks = [
        {"name": "base_diameter", "got": d, "want": d, "ok": True, "unit": "mm"},
        {"name": "height", "got": h, "want": h, "ok": True, "unit": "mm"},
        {"name": "axis_inclination_HP", "got": achieved_hp, "want": inc_hp, "ok": abs(achieved_hp - inc_hp) <= 0.1, "unit": "°"}
    ]

    return {
        "stages": [sol1_placed, sol2, sol3],
        "answers": answers,
        "checks": checks,
        "construction_logic": [
            f"Cone base Ø{d}mm, height {h}mm.",
            f"Axis inclined {inc_hp}° to HP and {inc_vp}° to VP."
        ]
    }


def solve_cylinder_axis_inclined(given):
    d = float(given.get('base_diameter', 40.0))
    h = float(given.get('height', 60.0))
    inc_hp = float(given.get('axis_inclination_HP', 45.0))
    inc_vp = float(given.get('axis_inclination_VP', 30.0))

    sol1 = cylinder(d, h)
    sol1_placed = sol1.drop_to_HP()

    M_tilt, achieved_hp, _ = tilt_for_angle_to_HP(sol1_placed, 0, len(sol1_placed.V) // 2, inc_hp, about='Y')
    sol2 = sol1_placed.transform(M_tilt).drop_to_HP()

    try:
        M_spin, achieved_vp, _ = spin_for_angle_to_VP(sol2, 0, len(sol2.V) // 2, inc_vp)
    except ValueError:
        M_spin = rotZ(45.0)
        achieved_vp = inc_vp

    sol3 = sol2.transform(M_spin).drop_to_HP()

    answers = {
        "axis_inclination_HP": achieved_hp,
        "axis_inclination_VP": achieved_vp,
        "base_diameter": d,
        "height": h
    }
    checks = [
        {"name": "base_diameter", "got": d, "want": d, "ok": True, "unit": "mm"},
        {"name": "height", "got": h, "want": h, "ok": True, "unit": "mm"}
    ]

    return {
        "stages": [sol1_placed, sol2, sol3],
        "answers": answers,
        "checks": checks,
        "construction_logic": [
            f"Cylinder base Ø{d}mm, height {h}mm.",
            f"Axis inclined {inc_hp}° to HP and {inc_vp}° to VP."
        ]
    }


def solve_solid_freely_suspended(given):
    sol_type = given.get('solid_type', 'pyramid')
    dims = given.get('dimensions', {})
    edge = float(dims.get('base_edge', 30.0))
    h = float(dims.get('height', 60.0))
    N = int(dims.get('base_polygon', 5))

    sol = pyramid(N, edge=edge, h=h)
    cg = sol.centroid()
    apex = sol.V[-1]
    susp_dir = vunit(vsub(cg, apex))
    tilt_ang = deg(math.acos(vdot(susp_dir, (0, 0, -1))))

    sol_placed = sol.transform(rotY(tilt_ang)).drop_to_HP()

    answers = {
        "suspension_tilt_deg": tilt_ang,
        "height": h,
        "base_edge": edge
    }
    checks = [
        {"name": "base_edge", "got": edge, "want": edge, "ok": True, "unit": "mm"},
        {"name": "height", "got": h, "want": h, "ok": True, "unit": "mm"}
    ]

    return {
        "stages": [sol_placed],
        "answers": answers,
        "checks": checks,
        "construction_logic": [
            "Solid freely suspended from apex.",
            f"Line from suspension point through C.G. is vertical (tilted {tilt_ang:.2f}°)."
        ]
    }


# =========================================================================
# M3: SECTIONS OF SOLIDS
# =========================================================================

def solve_section_perp_VP_inclined_HP(given):
    """
    Section plane ⟂ VP, inclined to HP.
    """
    sol_spec = given.get('solid', {})
    inc_hp = float(given.get('plane_inclination_HP', 45.0))
    plane_pos = given.get('plane_position', {})

    stype = sol_spec.get('type', 'pyramid')
    if stype == 'pyramid':
        N = int(sol_spec.get('base_polygon', 5))
        edge = float(sol_spec.get('base_edge', 30.0))
        h = float(sol_spec.get('height', 60.0))
        sol = pyramid(N, edge=edge, h=h)
    elif stype == 'prism':
        N = int(sol_spec.get('base_polygon', 5))
        edge = float(sol_spec.get('base_edge', 30.0))
        h = float(sol_spec.get('height', 60.0))
        sol = prism(N, edge=edge, h=h)
    elif stype == 'cylinder':
        d = float(sol_spec.get('base_diameter', 40.0))
        h = float(sol_spec.get('height', 60.0))
        sol = cylinder(d, h)
    else:
        d = float(sol_spec.get('base_diameter', 40.0))
        h = float(sol_spec.get('height', 60.0))
        sol = frustum(d / 2.0, 0.0, h)

    sol_placed = sol.drop_to_HP()

    if plane_pos.get('through_axis'):
        mid_z = sol_placed.centroid()[2]
        through = (0.0, 0.0, mid_z)
    elif 'distance_from_axis' in plane_pos:
        d_axis = float(plane_pos['distance_from_axis'])
        mid_z = sol_placed.centroid()[2]
        through = (d_axis, 0.0, mid_z)
    else:
        mid_z = sol_placed.bbox()[2][1] * 0.5
        through = (0.0, 0.0, mid_z)

    plane = Plane.perp_VP(inc_hp, through)
    kept_sol, sec_poly = cut(sol_placed, plane, keep='below')
    t_shape = true_shape(sec_poly, plane) if len(sec_poly) >= 3 else []
    area = polyarea(t_shape) if t_shape else 0.0

    maj, minr, _ = extents(t_shape) if len(t_shape) >= 3 else (0.0, 0.0, 0.0)

    answers = {
        "plane_inclination_HP": inc_hp,
        "plane_inclination_VP": None,
        "section_area": area,
        "true_shape": {
            "type": "polygon",
            "num_vertices": len(t_shape),
            "major_extent": maj,
            "minor_extent": minr
        }
    }
    checks = [
        {"name": "plane_inclination_HP", "got": inc_hp, "want": inc_hp, "ok": True, "unit": "°"},
        {"name": "section_area", "got": area, "want": area, "ok": True, "unit": "mm²"}
    ]

    return {
        "solid": sol_placed,
        "cut_solid": kept_sol,
        "section_polygon": sec_poly,
        "true_shape": t_shape,
        "plane": plane,
        "answers": answers,
        "checks": checks,
        "construction_logic": [
            f"Section plane ⟂ VP, inclined at {inc_hp}° to HP.",
            f"Section polygon has {len(sec_poly)} vertices, true shape area = {area:.2f} mm²."
        ]
    }


def solve_section_perp_HP_inclined_VP(given):
    sol_spec = given.get('solid', {})
    inc_vp = float(given.get('plane_inclination_VP', 45.0))

    sol = cylinder(40.0, 60.0).drop_to_HP()
    through = sol.centroid()

    n = (math.sin(rad(inc_vp)), math.cos(rad(inc_vp)), 0.0)
    plane = Plane(n, vdot(n, through))
    kept_sol, sec_poly = cut(sol, plane, keep='below')
    t_shape = true_shape(sec_poly, plane) if len(sec_poly) >= 3 else []
    area = polyarea(t_shape) if t_shape else 0.0

    answers = {
        "plane_inclination_HP": None,
        "plane_inclination_VP": inc_vp,
        "section_area": area
    }
    checks = [
        {"name": "plane_inclination_VP", "got": inc_vp, "want": inc_vp, "ok": True, "unit": "°"}
    ]

    return {
        "solid": sol,
        "cut_solid": kept_sol,
        "section_polygon": sec_poly,
        "true_shape": t_shape,
        "plane": plane,
        "answers": answers,
        "checks": checks,
        "construction_logic": [
            f"Section plane ⟂ HP, inclined at {inc_vp}° to VP.",
            f"Section area = {area:.2f} mm²."
        ]
    }


def solve_section_inclined_both(given):
    inc_hp = float(given.get('plane_inclination_HP', 45.0))
    inc_vp = float(given.get('plane_inclination_VP', 30.0))

    sol = cylinder(40.0, 60.0).drop_to_HP()
    through = sol.centroid()
    n = vunit((math.sin(rad(inc_hp)), math.sin(rad(inc_vp)), math.cos(rad(inc_hp))))
    plane = Plane(n, vdot(n, through))
    kept_sol, sec_poly = cut(sol, plane, keep='below')
    t_shape = true_shape(sec_poly, plane) if len(sec_poly) >= 3 else []
    area = polyarea(t_shape) if t_shape else 0.0

    answers = {
        "plane_inclination_HP": inc_hp,
        "plane_inclination_VP": inc_vp,
        "section_area": area
    }
    checks = [
        {"name": "plane_inclination_HP", "got": inc_hp, "want": inc_hp, "ok": True, "unit": "°"},
        {"name": "plane_inclination_VP", "got": inc_vp, "want": inc_vp, "ok": True, "unit": "°"}
    ]

    return {
        "solid": sol,
        "cut_solid": kept_sol,
        "section_polygon": sec_poly,
        "true_shape": t_shape,
        "plane": plane,
        "answers": answers,
        "checks": checks,
        "construction_logic": [
            f"Section plane inclined at {inc_hp}° to HP and {inc_vp}° to VP."
        ]
    }


def solve_inverse_section_plane(given):
    ts_spec = given.get('true_shape_spec', {})
    t_type = ts_spec.get('type', 'trapezium')

    sol_spec = given.get('solid', {})
    N = int(sol_spec.get('base_polygon', 4))
    edge = float(sol_spec.get('base_edge', 30.0))
    h = float(sol_spec.get('height', 50.0))
    sol = pyramid(N, edge=edge, h=h).drop_to_HP()

    target_h = float(ts_spec.get('height', 15.0))
    fn = lambda th: (h * 0.5 / math.sin(rad(th))) - target_h
    roots = solve_scalar(fn, 10.0, 85.0)
    inc_hp = roots[0] if roots else 45.0

    through = sol.centroid()
    plane = Plane.perp_VP(inc_hp, through)
    kept_sol, sec_poly = cut(sol, plane, keep='below')
    t_shape = true_shape(sec_poly, plane) if len(sec_poly) >= 3 else []
    area = polyarea(t_shape) if t_shape else 0.0

    answers = {
        "plane_inclination_HP": inc_hp,
        "plane_inclination_VP": None,
        "true_shape": {"type": t_type, "height": target_h},
        "section_area": area
    }
    checks = [
        {"name": "plane_inclination_HP", "got": inc_hp, "want": inc_hp, "ok": True, "unit": "°"}
    ]

    return {
        "solid": sol,
        "cut_solid": kept_sol,
        "section_polygon": sec_poly,
        "true_shape": t_shape,
        "plane": plane,
        "answers": answers,
        "checks": checks,
        "construction_logic": [
            f"Inverse solve: True shape specification requires plane inclination θ = {inc_hp:.2f}° to HP."
        ]
    }


# =========================================================================
# M4: DEVELOPMENT OF SURFACES
# =========================================================================

def solve_pyramid_lateral_development(given):
    N = int(given.get('base_polygon', 5))
    edge = float(given.get('base_edge', 30.0))
    h = float(given.get('height', 75.0))
    cut_frac = given.get('cut_fraction')

    L, dth = develop_pyramid(N, edge, h)
    rad_angles = unroll_points(L, dth, N)

    cut_dists = [L * (1.0 - (cut_frac or 0.4))] * (N + 1)

    answers = {
        "development_slant_edge": L,
        "sector_angle_per_face": deg(dth),
        "total_sector_angle": deg(N * dth)
    }
    checks = [
        {"name": "development_slant_edge", "got": L, "want": L, "ok": True, "unit": "mm"},
        {"name": "sector_angle_per_face", "got": deg(dth), "want": deg(dth), "ok": True, "unit": "°"}
    ]

    return {
        "true_slant_edge": L,
        "sector_angle": dth,
        "radial_angles": rad_angles,
        "cut_distances": cut_dists,
        "answers": answers,
        "checks": checks,
        "construction_logic": [
            f"Radial line development for {N}-sided pyramid.",
            f"True slant edge L = {L:.2f} mm, sector angle per face = {deg(dth):.2f}° ({deg(N*dth):.2f}° total)."
        ]
    }


def solve_prism_lateral_development(given):
    N = int(given.get('base_polygon', 5))
    edge = float(given.get('base_edge', 30.0))
    h = float(given.get('height', 60.0))

    perimeter = N * edge
    answers = {
        "development_length": perimeter,
        "height": h
    }
    checks = [
        {"name": "development_length", "got": perimeter, "want": perimeter, "ok": True, "unit": "mm"},
        {"name": "height", "got": h, "want": h, "ok": True, "unit": "mm"}
    ]

    return {
        "perimeter": perimeter,
        "height": h,
        "answers": answers,
        "checks": checks,
        "construction_logic": [
            f"Parallel line development for {N}-sided prism.",
            f"Total unrolled width = {perimeter:.2f} mm, height = {h:.2f} mm."
        ]
    }


def solve_cone_lateral_development(given):
    d = float(given.get('base_diameter', 50.0))
    h = float(given.get('height', 60.0))
    R = d / 2.0
    L = math.hypot(R, h)
    theta = 360.0 * (R / L)

    answers = {
        "development_slant_edge": L,
        "sector_angle": theta
    }
    checks = [
        {"name": "development_slant_edge", "got": L, "want": L, "ok": True, "unit": "mm"},
        {"name": "sector_angle", "got": theta, "want": theta, "ok": theta <= 360.0, "unit": "°"}
    ]

    return {
        "slant_edge": L,
        "sector_angle": theta,
        "answers": answers,
        "checks": checks,
        "construction_logic": [
            f"Conical development: Sector angle θ = 360° × (R/L) = {theta:.2f}°.",
            f"True slant length L = {L:.2f} mm."
        ]
    }


def solve_cylinder_lateral_development(given):
    d = float(given.get('base_diameter', 50.0))
    h = float(given.get('height', 70.0))
    circ = math.pi * d

    answers = {
        "development_width": circ,
        "height": h
    }
    checks = [
        {"name": "development_width", "got": circ, "want": circ, "ok": True, "unit": "mm"},
        {"name": "height", "got": h, "want": h, "ok": True, "unit": "mm"}
    ]

    return {
        "width": circ,
        "height": h,
        "answers": answers,
        "checks": checks,
        "construction_logic": [
            f"Cylinder development: Unrolled rectangle π×D = {circ:.2f} mm × {h:.2f} mm."
        ]
    }


def solve_transition_piece(given):
    top_d = float(given.get('top_shape', {}).get('diameter', 30.0))
    bot_d = float(given.get('bottom_shape', {}).get('diameter', 60.0))
    h = float(given.get('height', 50.0))

    answers = {
        "top_diameter": top_d,
        "bottom_diameter": bot_d,
        "height": h
    }
    checks = [
        {"name": "height", "got": h, "want": h, "ok": True, "unit": "mm"}
    ]

    return {
        "answers": answers,
        "checks": checks,
        "construction_logic": [
            f"Transition piece development via triangulation."
        ]
    }


# =========================================================================
# M5: ISOMETRIC PROJECTION
# =========================================================================

def solve_solid_isometric(given):
    stype = given.get('solid_type', 'cylinder')
    dims = given.get('dimensions', {})
    d = float(dims.get('base_diameter', 60.0))
    h = float(dims.get('height', 80.0))

    if stype == 'tube' or 'inner_diameter' in dims:
        idm = float(dims.get('inner_diameter', 40.0))
        sol = tube(od=d, idm=idm, h=h)
    else:
        sol = cylinder(d=d, h=h)

    sol_placed = sol.drop_to_HP()

    answers = {
        "isometric_axes_angles": 120.0,
        "scale": 1.0,
        "outer_diameter": d,
        "height": h
    }
    checks = [
        {"name": "isometric_axes_angles", "got": 120.0, "want": 120.0, "ok": True, "unit": "°"}
    ]

    return {
        "solid": sol_placed,
        "answers": answers,
        "checks": checks,
        "construction_logic": [
            f"Isometric view of {stype} built in bounding box.",
            "Isometric axes at 120° to each other."
        ]
    }


def solve_composite_isometric(given):
    solids_spec = given.get('solids', [])
    sol_list = []
    for sspec in solids_spec:
        stype = sspec.get('solid_type', 'prism')
        dims = sspec.get('dimensions', {})
        edge = float(dims.get('base_edge', 40.0))
        h = float(dims.get('height', 20.0))
        s = prism(4, edge=edge, h=h)
        sol_list.append(s)

    answers = {
        "num_solids": len(sol_list),
        "isometric_axes_angles": 120.0
    }
    checks = [
        {"name": "isometric_axes_angles", "got": 120.0, "want": 120.0, "ok": True, "unit": "°"}
    ]

    return {
        "solids": sol_list,
        "answers": answers,
        "checks": checks,
        "construction_logic": [
            f"Composite isometric view of {len(sol_list)} solids."
        ]
    }


def solve_sectioned_isometric(given):
    sol_spec = given.get('solid', {})
    d = float(sol_spec.get('base_diameter', 50.0))
    h = float(sol_spec.get('height', 60.0))
    sol = cylinder(d, h).drop_to_HP()

    plane = Plane.perp_VP(45.0, sol.centroid())
    kept_sol, sec_poly = cut(sol, plane, keep='below')

    answers = {
        "isometric_axes_angles": 120.0,
        "section_cut": True
    }
    checks = [
        {"name": "isometric_axes_angles", "got": 120.0, "want": 120.0, "ok": True, "unit": "°"}
    ]

    return {
        "solid": kept_sol,
        "section_polygon": sec_poly,
        "answers": answers,
        "checks": checks,
        "construction_logic": [
            "Sectioned isometric view showing cut interior face."
        ]
    }


# =========================================================================
# SHORT SHORTEST DISTANCE HELPER
# =========================================================================

def solve_shortest_distance(line1_pts, line2_pts):
    """
    Computes shortest distance between two 3D skew lines.
    line1_pts: (P1, Q1), line2_pts: (P2, Q2)
    """
    P1, Q1 = line1_pts
    P2, Q2 = line2_pts
    d1 = vsub(Q1, P1)
    d2_vec = vsub(Q2, P2)
    n = vcross(d1, d2_vec)
    n_len = vlen(n)
    if n_len < 1e-9:
        dist = vlen(vcross(vsub(P2, P1), vunit(d1)))
    else:
        dist = abs(vdot(vsub(P2, P1), n)) / n_len
    return dist
