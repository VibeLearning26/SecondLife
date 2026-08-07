# egplate — deterministic engineering-graphics plate engine

A pure-standard-library generator that produces textbook-quality **KTU
Engineering Graphics** drawing plates as true-scale A3 SVG. No CAD kernel, no
image model, no network, no third-party packages. Every number on a plate is
computed from first principles and **re-checked by the plate itself** before it
is written.

Units are millimetres throughout; the SVG is emitted at `1 unit = 1 mm`, so a
plate prints true 1:1 on A3 landscape (420 × 297).

---

## Why it exists

Engineering-graphics solutions are geometry, not artwork. Each plate solves the
problem numerically (tilt angles, section shapes, development lengths,
isometric foreshortening) and then *draws the construction the textbook uses*,
with the correct ISO/IS-10714 line types. Because the geometry is solved, not
traced, the answer can be verified: every plate carries a **SELF-CHECK** box
whose values are recomputed independently of the drawing code.

## Design principles

1. **Deterministic.** Same input → byte-identical SVG. No randomness, no fonts
   fetched at runtime, no floating-point-order surprises in the layout.
2. **Solved, not hand-placed.** Tilt/spin angles come from a scan-and-bisect
   root finder (`solve_scalar`), auxiliary constructions find their own empty
   rectangle on the sheet (`Sheet.find_free`), and point labels dodge collisions
   via an ink-occupancy grid (`Sheet._flush_labels`). Nothing is positioned by
   eye.
3. **Self-verifying.** `Sheet.check(name, got, want, tol)` records an assertion;
   `checks_box` renders the results on the plate. The M4/M5 modules additionally
   `sys.exit(1)` if any check fails, so the build is green only when the geometry
   is right.
4. **Correct line typing.** Visible outline 0.62, hidden 0.30 dashed,
   centre/axis, construction, projector, dimension, section-cut and hatch styles
   are all distinct and listed in the on-plate legend.

## File layout

```
egplate/
  core.py      3D vector/matrix maths, numeric solvers, 2D line geometry,
               SVG styles, and the Sheet class (A3 sheet, ink grid, primitives,
               dimensions, hatching, labels, frame, title block, self-checks).
  solids.py    Parametric solid library (pyramid, prism, frustum/cone, cylinder,
               hollow tube) as polyhedral meshes; rigid placement solvers
               (tilt-for-angle-to-HP, spin-for-angle-to-VP); orthographic
               visibility (convex face test + general ray-cast for non-convex);
               plane sectioning (Sutherland–Hodgman clip), true shape, surface
               development, and the isometric transform.
  draw.py      Turns a placed solid into a correctly line-typed view; named-vertex
               labelling with view suffixes (a / a′ / a″); projectors; centre
               lines; stage-column packing; the shared LEGEND.
  layout.py    Automatic stage packing: one column per stage, equal gutters, so
               multi-stage plates never overlap by hand.
  plate_m1.py  Module 1 — projections of a straight line.
  plate_m2.py  Module 2 — projections of a solid (pyramid on a base corner).
  plate_m3.py  Module 3 — section of a cylinder + true shape of the section.
  plate_m4.py  Module 4 — development of a cut pentagonal pyramid.
  plate_m5.py  Module 5 — isometric view of a hollow cylinder on a generator.
  genline.py   Generic straight-line SOLVER (constraint propagation over
               TL/θ/φ/Δx/Δy/Δz/FV/TV/α/β/end positions) + auto-layout renderer
               that draws the textbook single superposed rotating-line figure
               for ANY first-quadrant line question, including trace location
               by producing the views when the ends are off the planes.
  qgen.py      One-command front end for genline (see "10-minute workflow").
  build.py     Build + verify every plate; optional PNG preview if a renderer
               (ImageMagick / cairosvg) is installed.
plates/        Generated A3 SVG plates + index.html gallery.
```

## The 10-minute workflow

For a NEW question, do not start from a blank file.

**Straight-line questions (Module 1): one command, under a minute.**
Pass exactly what the question gives — the solver propagates the standard
relations (TL·sinθ=Δz, TL·sinφ=Δy, FV²=Δx²+Δz², TV²=Δx²+Δy², apparent angles,
end heights/depths) until everything is known, then renders the finished plate:

```
python3 qgen.py line --tl 100 --hp 45 --vp 30 --a-on-hp --b-in-vp
python3 qgen.py line --tl 80 --hp 30 --za 20 --ya 10 --q "…question text…"
python3 qgen.py line --fv 70 --tv 60 --dz 50 --ya 15      # find TL and angles
```

If the data is insufficient it exits with `UNDERDETERMINED:` and lists what is
still unknown; if the givens contradict each other it exits `INCONSISTENT:`.
Impossible questions (sin²θ+sin²φ>1) are rejected.  Output: `plates/<name>.svg`
plus a 230-dpi PNG when ImageMagick is present.

**Solids questions (Modules 2–5): edit the params, not the code.**
Every plate script keeps ALL question data (dimensions, angles, resting
condition, cut-plane definition) in variables at the top; positions are solved
by `tilt_*`/`spin_*`/`cut()` and every label, dimension, note and answer is
computed from the solved geometry.  So the drill is: copy the closest
`plate_mN.py`, change the numbers in the params block, run it — the self-check
box tells you immediately whether the new answer is right.  Budget: ~10 min,
of which most is reading the question and picking the template.

## Projection & coordinate convention

Right-handed 3D: **x** runs along the XY reference line (left–right), **y** is
distance *in front of* the VP (depth), **z** is height above the HP.

First-angle projection, as placed by `Frame`:

| view | sheet point |
|------|-------------|
| FV (front) | `(x0 + x,  yxy − z)` — above XY |
| TV (top)   | `(x0 + x,  yxy + dvp + y)` — below XY |
| SV (side)  | `(x0 + dvp + y,  yxy − z)` — beside the FV |

Point labelling follows the usual convention: plain in the TV (`a`), primed in
the FV (`a′`), double-primed in the SV (`a″`).

## The five modules

### Module 1 — Projections of a straight line
Line AB, true length 70. A is 20 above HP / 50 in front of VP; B is 50 above HP
/ 68 in front of VP. Three stages: (I) set out the two true-length triangles to
read the inclinations, (II) swing the views back onto one projector, (III) the
required projections, dimensioned.
**Result:** θ (with HP) = 25.38°, φ (with VP) = 14.90°, FV a′b′ = 67.65,
TV ab = 63.25. The plate confirms sin²θ + sin²φ < 1, so the data are compatible
and the oblique line is unique.

### Module 2 — Projections of a solid
Pentagonal pyramid, base edge 40, height 60, resting on a **corner** of its base
so the slant edge through that corner makes 60° with the HP and 30° with the VP.
The tilt about the resting corner is found by root-finding (−59.56°), selecting
the root where the corner is the *only* point on the HP; the spin is solved with
the degenerate double-root handler because 60° + 30° = 90° forces the edge
parallel to the profile plane.
**Result:** slant edge = 68.98; achieved angles 60.00° / 30.00°; resting corner
z = 0, next vertex at 20.27.

### Module 3 — Section of solids + true shape
Cylinder ⌀30 × 80 lying on the HP, axis ∥ HP and 30° to the VP, cut by a plane
⊥ VP, 40° to the HP, through the mid-point of the axis. Front view + sectional
top view + auxiliary true shape.
**Result:** the section is an ellipse, minor = ⌀ = 30.00, major = ⌀/sin ψ =
53.89 where ψ = 33.83° is the *true* angle between plane and axis (not 40°,
because the axis is itself swung 30° in plan). Shoelace area matches πab/4 to
0.03 mm²; the auxiliary-view distance transfer is checked exact.

### Module 4 — Development of surfaces
Pentagonal pyramid, base edge 30, axis 75, base on the HP with one base edge
30° to the VP, cut by a plane ⊥ VP at 40° to the HP through the middle of the
axis. Sectioned projections + radial-line development of the **bottom portion**.
**Result:** true slant edge L = √(R² + h²) = 79.22; sector angle per face
Δθ = 2·sin⁻¹(15/L) = 21.83° (109.14° total). The plane cuts the five slant
edges at true distances 38.46 / 53.59 / 48.97 / 34.66 / 30.96 from the apex,
set off along the fan generators; developed cut-line length = 3-D section
perimeter = 92.02 (checked equal).

### Module 5 — Isometric view
Hollow cylinder, ⌀60 outside, ⌀40 bore, 80 long, **resting on one of its
generators on the ground** with the axis parallel to the VP. Orthographic FV,
end view and TV (bore as hidden lines, resting generator highlighted on XY)
plus the isometric **view** (true lengths along the isometric axes; × 0.8165
gives the isometric projection), built in an enclosing 80 × 60 × 60 box.
Visibility in the isometric comes from the per-edge ray-cast because the tube
is non-convex; hidden lines are omitted, as is conventional in isometrics.
**Result:** axis horizontal at 30 above the ground, ∥ VP; OD/ID/length
recomputed from the mesh = 60.00 / 40.00 / 80.00; the 80 axis is drawn true
length in the isometric (checked).

## Line conventions (ISO / IS 10714)

| style | weight | use |
|-------|--------|-----|
| outline | 0.62 | visible edges |
| hidden | 0.30 dashed | hidden edges |
| centre | 0.25 long-dash-dot | axes, centre lines |
| cons / consd | 0.15 (orange) | construction lines |
| proj | 0.10 | projectors |
| dim | 0.20 (red) | dimensions |
| rest | 1.30 (red) | the feature named in the question |
| cut | 0.55 chain-dot (purple) | section-cut trace (V.T.) |
| hatch | 0.18 (green) | 45° section hatching |

## Build & verify

```
cd egplate
python build.py            # build + self-verify all five plates
python build.py --png      # also rasterise previews (needs ImageMagick/cairosvg)
```

Each module can also be run alone (`python plate_m3.py`); it prints its key
computed values and, for M4/M5, exits non-zero if a self-check fails. The SVGs
land in `../plates/`; open `../plates/index.html` for a gallery.

### Verification philosophy

The drawings are a *consequence* of the solved geometry, and the SELF-CHECK box
on each plate recomputes the answer independently (e.g. M3 checks the ellipse
major against ⌀/sin ψ and the section area against πab/4; M5 checks the ellipse
ratio against √3 and the axis foreshortening against √(2⁄3)). A plate is only as
trustworthy as those checks, so they are written to fail loudly rather than to
pass cosmetically.
