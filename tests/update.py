#!/usr/bin/env python3
"""Write the netlists and the expected pictures of the test designs again.

    python3 tests/update.py              pictures only (no Yosys needed)
    python3 tests/update.py --netlists   netlists with Yosys, then pictures

Run it after a change that is meant to change the pictures, then read
"git diff tests/expected" and render what changed before committing: the
tests only say that the output is the same as before, not that it is right.
"""

import argparse
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))

import cases  # noqa: E402
import rtl2fsm  # noqa: E402

SCRIPT = os.path.join(os.path.dirname(HERE), "rtl2fsm.py")


def picture(case, *options):
    return subprocess.run(
        [sys.executable, SCRIPT, "--json", cases.netlist(case)] +
        list(options), check=True, capture_output=True, text=True).stdout


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--netlists", action="store_true",
                        help="run Yosys and write the netlists again")
    parser.add_argument("--yosys", default=os.environ.get("YOSYS", "yosys"),
                        help="Yosys executable")
    args = parser.parse_args()

    for case in cases.CASES:
        if args.netlists:
            design = rtl2fsm.run_yosys(
                [os.path.join(cases.DESIGNS, case["file"])], case["top"],
                case["sv"], args.yosys, case.get("force", ()))
            # Yosys records absolute source paths: keep them relative
            text = json.dumps(design, indent=1, sort_keys=True)
            text = text.replace(cases.DESIGNS + os.sep, "tests/designs/")
            with open(cases.netlist(case), "w") as handle:
                handle.write(text + "\n")
        options = case.get("options", [])
        for layout in cases.LAYOUTS:
            with open(cases.expected(case, layout), "w") as handle:
                handle.write(picture(case, "--layout", layout, *options))
        for name in cases.FORMATS:
            with open(cases.expected_format(case, name), "w") as handle:
                handle.write(picture(case, "--format", name, *options))
    print("wrote %d netlists and %d pictures" % (
        len(cases.CASES) if args.netlists else 0,
        len(cases.CASES) * (len(cases.LAYOUTS) + len(cases.FORMATS))))


if __name__ == "__main__":
    main()
