# -*- coding: utf-8 -*-
"""
Universal SVG Renderer — converts any SVG plate to PNG and PDF.

Usage:
  python render.py                          # renders plate_output.svg
  python render.py plate.svg                # renders specific SVG
  python render.py plate.svg -o output.png  # custom output name

Requires: PySide6.
"""
import os, sys

OUT = os.path.dirname(os.path.abspath(__file__))
os.environ['QT_QPA_PLATFORM'] = 'offscreen'

# Find SVG to render
if len(sys.argv) > 1 and not sys.argv[1].startswith('-'):
    SVG = sys.argv[1]
    if not os.path.isabs(SVG):
        SVG = os.path.join(OUT, SVG)
else:
    SVG = os.path.join(OUT, 'plate_output.svg')

# Custom output name
custom_out = None
if '-o' in sys.argv:
    idx = sys.argv.index('-o')
    if idx + 1 < len(sys.argv):
        custom_out = sys.argv[idx + 1]

if not os.path.exists(SVG):
    print('ERROR: SVG file not found:', SVG)
    print('Run plate.py first to generate the SVG.')
    sys.exit(1)

# Load Qt
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QRectF, QMarginsF
from PySide6.QtGui import QPainter, QImage, QColor, QPdfWriter, QPageSize, QPageLayout, QFontDatabase
from PySide6 import QtSvg

app = QApplication(sys.argv)

# Load system fonts explicitly for offscreen rendering
for fpath in ['C:/Windows/Fonts/arial.ttf', 'C:/Windows/Fonts/times.ttf', 'C:/Windows/Fonts/verdana.ttf']:
    if os.path.exists(fpath):
        fid = QFontDatabase.addApplicationFont(fpath)
        if fid >= 0:
            loaded = QFontDatabase.applicationFontFamilies(fid)
            print('Loaded font:', loaded)


def render_png(dst, width_px, sx=0.0, sy=0.0, sw=420.0, sh=297.0):
    """Render SVG to PNG at specified width."""
    ren = QtSvg.QSvgRenderer(SVG)
    if not ren.isValid():
        raise RuntimeError('SVG failed to parse: ' + SVG)
    scale = width_px / sw
    img = QImage(int(width_px), int(round(sh * scale)), QImage.Format_RGB32)
    img.fill(QColor('white'))
    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing, True)
    p.setRenderHint(QPainter.TextAntialiasing, True)
    p.scale(scale, scale)
    p.translate(-sx, -sy)
    ren.render(p, QRectF(0, 0, sw, sh))
    p.end()
    img.save(dst)
    print('  PNG:', dst, img.width(), 'x', img.height())
    return dst


def render_pdf(dst):
    """Render SVG to PDF (A3 landscape)."""
    ren = QtSvg.QSvgRenderer(SVG)
    pdf = QPdfWriter(dst)
    pdf.setPageSize(QPageSize(QPageSize.A3))
    pdf.setPageOrientation(QPageLayout.Landscape)
    pdf.setResolution(600)
    pdf.setPageMargins(QMarginsF(0, 0, 0, 0))
    p = QPainter(pdf)
    s = min(p.viewport().width() / 420.0, p.viewport().height() / 297.0)
    p.scale(s, s)
    ren.render(p, QRectF(0, 0, 420, 297))
    p.end()
    print('  PDF:', dst, os.path.getsize(dst), 'bytes')
    return dst


if __name__ == '__main__':
    base = os.path.splitext(SVG)[0]
    if custom_out:
        base = os.path.splitext(custom_out)[0]
    
    print('Rendering:', SVG)
    
    # Full plate PNG (high resolution)
    render_png(base + '.png', 3200)
    
    # Overview PNG (screen resolution)
    render_png(base + '_overview.png', 1500)
    
    # PDF
    render_pdf(base + '.pdf')
    
    print('Done!')
