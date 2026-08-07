# -*- coding: utf-8 -*-
"""qgen.py — one-command plate generator.

    python3 qgen.py line --tl 100 --hp 45 --vp 30 --a-on-hp --b-in-vp
    python3 qgen.py line --tl 80 --hp 30 --za 20
    python3 qgen.py line --fv 70 --tv 60 --dz 50 --ya 15
    python3 qgen.py line --tl 90 --al 40 --be 25        (apparent angles)

Feed it whatever the question gives; it solves the rest, or tells you
exactly what is still missing.  Output: plates/GEN_line.svg (+ .png when
ImageMagick is available) — polished A3 sheet with construction, traces,
answer box, and recomputed self-checks.
"""
import argparse, os, shutil, subprocess, sys
import genline

OUT = os.path.dirname(os.path.abspath(__file__))

ARGMAP = [
    ('tl', 'TL', 'true length'),
    ('hp', 'TH', 'inclination to the HP, deg (theta)'),
    ('vp', 'PH', 'inclination to the VP, deg (phi)'),
    ('fv', 'LFV', "front-view length a'b'"),
    ('tv', 'LTV', 'top-view length ab'),
    ('dx', 'DX', 'distance between end projectors'),
    ('dz', 'DZ', 'difference of heights of the ends'),
    ('dy', 'DY', 'difference of depths of the ends'),
    ('al', 'AL', 'apparent angle of FV with XY (alpha)'),
    ('be', 'BE', 'apparent angle of TV with XY (beta)'),
    ('za', 'ZA', 'height of end A above the HP'),
    ('zb', 'ZB', 'height of end B above the HP'),
    ('ya', 'YA', 'depth of end A before the VP'),
    ('yb', 'YB', 'depth of end B before the VP'),
]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='kind', required=True)
    lp = sub.add_parser('line', help='straight-line problem (Module 1)')
    for flag, _, hlp in ARGMAP:
        lp.add_argument('--' + flag, type=float, default=None, help=hlp)
    lp.add_argument('--a-on-hp', action='store_true', help='end A rests on the HP (zA=0)')
    lp.add_argument('--b-on-hp', action='store_true', help='end B rests on the HP (zB=0)')
    lp.add_argument('--a-in-vp', action='store_true', help='end A lies in the VP (yA=0)')
    lp.add_argument('--b-in-vp', action='store_true', help='end B lies in the VP (yB=0)')
    lp.add_argument('--q', default='', help='question text for the sheet subtitle')
    lp.add_argument('--o', default='GEN_line', help='output basename (default GEN_line)')
    a = ap.parse_args(argv)

    given = {key: getattr(a, flag) for flag, key, _ in ARGMAP}
    if a.a_on_hp: given['ZA'] = 0.0
    if a.b_on_hp: given['ZB'] = 0.0
    if a.a_in_vp: given['YA'] = 0.0
    if a.b_in_vp: given['YB'] = 0.0

    try:
        v = genline.solve(given)
    except genline.Underdetermined as e:
        sys.exit('UNDERDETERMINED: %s' % e)
    except genline.Inconsistent as e:
        sys.exit('INCONSISTENT: %s' % e)

    svg = os.path.join(OUT, '..', 'plates', a.o + '.svg')
    genline.render(v, svg, qtext=a.q, module='GENERATED')
    print('TL %.4f  theta %.4f  phi %.4f' % (v['TL'], v['TH'], v['PH']))
    print("FV a'b' %.4f  TV ab %.4f  alpha %.4f  beta %.4f"
          % (v['LFV'], v['LTV'], v['AL'], v['BE']))
    print('A (z=%.2f, y=%.2f)  B (z=%.2f, y=%.2f)'
          % (v['ZA'], v['YA'], v['ZB'], v['YB']))
    if v.get('_assumed'):
        print('assumed: ' + '; '.join(v['_assumed']))
    print('saved %s' % os.path.normpath(svg))

    for exe in ('magick', 'convert'):
        if shutil.which(exe):
            png = os.path.join(OUT, '..', 'png', a.o + '.png')
            subprocess.run([exe, '-density', '230', '-background', 'white',
                            svg, png], check=True)
            print('saved %s' % os.path.normpath(png))
            break


if __name__ == '__main__':
    main()
