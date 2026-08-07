# -*- coding: utf-8 -*-
"""eg_solve.py -- CLI entry point for Engineering Graphics Master Solver Engine.

Usage:
  python eg_solve.py problem.json
  python eg_solve.py --inline '{"module": "PROJECTIONS_OF_LINES", "subtype": "line_given_length_angles", ...}'
"""

import argparse
import json
import os
import sys

from solver import solve_engineering_graphics


def main():
    parser = argparse.ArgumentParser(description="Engineering Graphics Master Solver CLI")
    parser.add_argument("spec_file", nargs="?", help="Path to JSON problem specification file")
    parser.add_argument("--inline", type=str, help="Inline JSON problem specification string")

    args = parser.parse_args()

    if args.inline:
        spec = json.loads(args.inline)
    elif args.spec_file:
        with open(args.spec_file, 'r', encoding='utf-8') as f:
            spec = json.load(f)
    else:
        # Default sample problem spec if no argument passed
        spec = {
            "module": "PROJECTIONS_OF_LINES",
            "subtype": "line_given_length_angles",
            "given": {
                "length": 70.0,
                "theta_HP": 25.38,
                "phi_VP": 14.90,
                "position": {"end_A": [50.0, 50.0, 20.0]}
            },
            "conventions": {
                "projection": "FIRST_ANGLE",
                "scale": 1.0,
                "sheet": "A3_LANDSCAPE"
            },
            "output_requirements": ["FV", "TV"]
        }

    result = solve_engineering_graphics(spec)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
