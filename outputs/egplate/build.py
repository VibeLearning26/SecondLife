# -*- coding: utf-8 -*-
"""egplate.build -- build every plate, verify its self-checks, and (if a
rasteriser is present) emit PNG previews.

Usage:  python build.py            # build + verify all plates
        python build.py --png      # also rasterise to ../png (needs a renderer)

Pure standard library.  Each plate module is run as a subprocess; a module that
fails any of its embedded self-checks exits non-zero and is reported here.
"""
import os, sys, subprocess, shutil, time

HERE = os.path.dirname(os.path.abspath(__file__))
PLATES = os.path.join(HERE, '..', 'plates')
PNG = os.path.join(HERE, '..', 'png')

MODULES = [
    ('plate_m1.py', 'M1_line_AB.svg', 'Projections of a straight line'),
    ('plate_m2.py', 'M2_pentagonal_pyramid.svg', 'Projections of solids — pyramid on a corner'),
    ('plate_m3.py', 'M3_cylinder_section.svg', 'Section of solids — cylinder, true shape'),
    ('plate_m4.py', 'M4_pyramid_development.svg', 'Development — cut pentagonal pyramid'),
    ('plate_m5.py', 'M5_hollow_cylinder_isometric.svg', 'Isometric — tube on a generator'),
]


def run_module(py):
    t0 = time.time()
    r = subprocess.run([sys.executable, py], cwd=HERE,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    dt = time.time() - t0
    return r.returncode, r.stdout.decode('utf-8', 'replace'), dt


def find_renderer():
    """Return a callable(svg_path, png_path, width_px) or None."""
    for exe in ('magick', 'convert'):
        if shutil.which(exe):
            def _magick(svg, png, w, exe=exe):
                subprocess.run([exe, '-density', '230', '-background', 'white',
                                svg, '-resize', str(w), png], check=True)
            return 'ImageMagick (%s)' % exe, _magick
    try:
        import cairosvg
        def _cairo(svg, png, w):
            cairosvg.svg2png(url=svg, write_to=png, output_width=w,
                             background_color='white')
        return 'cairosvg', _cairo
    except Exception:
        pass
    return None, None


def main():
    want_png = '--png' in sys.argv[1:]
    os.makedirs(PLATES, exist_ok=True)
    print('egplate build  (%d modules)' % len(MODULES))
    print('-' * 68)
    failed = []
    for py, svg, desc in MODULES:
        code, out, dt = run_module(py)
        ok = (code == 0)
        svg_path = os.path.join(PLATES, svg)
        exists = os.path.exists(svg_path)
        status = 'OK ' if (ok and exists) else 'FAIL'
        print('[%s] %-26s %5.2fs   %s' % (status, svg, dt, desc))
        last = [ln for ln in out.splitlines() if ln.strip()]
        if last:
            print('        ' + last[-1])
        if not (ok and exists):
            failed.append((py, out))
    print('-' * 68)

    if want_png and not failed:
        name, fn = find_renderer()
        if fn is None:
            print('PNG requested but no renderer found '
                  '(install ImageMagick or `pip install cairosvg`).')
        else:
            os.makedirs(PNG, exist_ok=True)
            print('rasterising with %s -> %s' % (name, os.path.abspath(PNG)))
            for _, svg, _ in MODULES:
                dst = os.path.join(PNG, os.path.splitext(svg)[0] + '.png')
                fn(os.path.join(PLATES, svg), dst, 2400)
                print('  wrote', os.path.basename(dst))

    if failed:
        print('\n%d module(s) FAILED:' % len(failed))
        for py, out in failed:
            print('\n===== %s =====' % py)
            print(out)
        sys.exit(1)
    print('all %d plates built and self-verified.' % len(MODULES))


if __name__ == '__main__':
    main()
