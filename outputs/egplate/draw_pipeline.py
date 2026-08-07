# -*- coding: utf-8 -*-
"""egplate.draw_pipeline -- Drawing engine that takes solver output geometry
and emits fully layout-managed, ISO-dimensioned SVG plates.
"""
import math, os
from core import Sheet, Frame, rad, deg, BLUE, RED, ORANGE, d2
from draw import view, outline_pts, bbox, projectors, carry, axis_line, stage_columns, LEGEND


class DrawingEngine:
    def __init__(self, geometry, conventions=None, title="ENGINEERING GRAPHICS PLATE", module="MODULE"):
        self.geometry = geometry
        self.conventions = conventions or {}
        self.title = title
        self.module_name = module
        self.sheet = Sheet(
            w=420.0, h=297.0,
            title=title,
            sub=conventions.get('sub', 'First-Angle Projection · Scale 1:1 · Dimensions in mm'),
            module=module,
            ref='KTU / ISO 10714 Standard Solver'
        )

    def render(self, svg_path):
        self.sheet.frame()
        self.sheet.xyline(135.0)

        # Draw stages if available
        stages = self.geometry.get('stages')
        if stages:
            num_stages = len(stages)
            xs = stage_columns([60.0] * num_stages, 30.0, 390.0)
            for i, sol in enumerate(stages):
                fr_fv = Frame('FV', xs[i], 135.0)
                fr_tv = Frame('TV', xs[i], 135.0, dvp=20.0)
                view(self.sheet, sol, fr_fv)
                view(self.sheet, sol, fr_tv)
                projectors(self.sheet, sol, fr_fv, fr_tv)
                self.sheet.stage_cap(xs[i], 35.0, str(i + 1), [f"Stage {i + 1} View"])

        # Add checks
        checks = self.geometry.get('checks', [])
        for chk in checks:
            self.sheet.check(chk['name'], chk['got'], chk['want'], tol=0.1, unit=chk.get('unit', ''))

        # Add notes / construction logic
        notes = self.geometry.get('construction_logic', [])
        if notes:
            self.sheet.notes(14, 210, notes, title='CONSTRUCTION LOGIC')

        # Add checks box & legend
        self.sheet.checks_box(210, 210, 100)
        self.sheet.legend(320, 210, LEGEND, 85)

        os.makedirs(os.path.dirname(os.path.abspath(svg_path)), exist_ok=True)
        self.sheet.save(svg_path)
        return svg_path
