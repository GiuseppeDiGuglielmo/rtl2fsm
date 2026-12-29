"""Tests of rtl2fsm.py. Run them from the top folder:

    python3 -m unittest discover tests -v

Only Python is needed for the first groups. The others are skipped if the
tool they need is not installed:

  pictures     the pictures written from the netlists in tests/netlists are
               the ones in tests/expected, for TikZ, Graphviz and Mermaid
               (Python only; Graphviz to check that it accepts its files)
  simulation   every state and input combination of a design is simulated,
               and the next state and the outputs are the ones of the
               extracted transitions (Icarus Verilog; also Yosys for the
               variant that reads the Verilog source)
  latex        the pictures compile (pdflatex; Graphviz for the dot layout)

Set the environment variable YOSYS to use a Yosys that is not on the PATH.
"""

import itertools
import json
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))

import cases  # noqa: E402
import rtl2fsm  # noqa: E402

SCRIPT = os.path.join(os.path.dirname(HERE), "rtl2fsm.py")
YOSYS = shutil.which(os.environ.get("YOSYS", "yosys"))
IVERILOG = shutil.which("iverilog") and shutil.which("vvp")
PDFLATEX = shutil.which("pdflatex")
DOT = shutil.which("dot")


def run(*args):
    """Run the script; returns (exit code, standard output, standard error)."""
    done = subprocess.run([sys.executable, SCRIPT] + list(args),
                          capture_output=True, text=True)
    return done.returncode, done.stdout, done.stderr


def design_path(name):
    return os.path.join(cases.DESIGNS, name)


class MergeCubes(unittest.TestCase):
    def test_keeps_the_function(self):
        """Merged cubes cover the same input combinations as before."""
        rng = random.Random(1)
        n = 5

        def table(cubes):
            return [any(all(point[k] == v for k, v in cube.items())
                        for cube in cubes)
                    for point in itertools.product((0, 1), repeat=n)]

        for _ in range(3000):
            cubes = [{v: rng.randint(0, 1)
                      for v in rng.sample(range(n), rng.randint(0, n))}
                     for _ in range(rng.randint(1, 6))]
            self.assertEqual(table(cubes), table(rtl2fsm.merge_cubes(cubes)),
                             cubes)


class Pictures(unittest.TestCase):
    maxDiff = None

    def test_expected_pictures(self):
        for case in cases.CASES:
            for layout in cases.LAYOUTS:
                with self.subTest(design=case["name"], layout=layout):
                    code, out, err = run("--json", cases.netlist(case),
                                         "--layout", layout,
                                         *case.get("options", []))
                    self.assertEqual(code, 0, err)
                    with open(cases.expected(case, layout)) as handle:
                        self.assertEqual(out, handle.read())

    def test_expected_formats(self):
        for case in cases.CASES:
            for name in cases.FORMATS:
                with self.subTest(design=case["name"], format=name):
                    code, out, err = run("--json", cases.netlist(case),
                                         "--format", name,
                                         *case.get("options", []))
                    self.assertEqual(code, 0, err)
                    with open(cases.expected_format(case, name)) as handle:
                        self.assertEqual(out, handle.read())

    @unittest.skipUnless(DOT, "Graphviz is not installed")
    def test_graphviz_accepts_dot(self):
        for case in cases.CASES:
            with self.subTest(design=case["name"]):
                done = subprocess.run(
                    ["dot", "-Tsvg", cases.expected_format(case, "dot")],
                    capture_output=True, text=True)
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertEqual(done.stderr, "")

    def test_escapes(self):
        self.assertEqual(rtl2fsm.dot_text('a "b" \\ c'),
                         '"a \\"b\\" \\\\ c"')
        self.assertEqual(rtl2fsm.mermaid_text("a < b & c: d"),
                         "a #lt; b #amp; c#58; d")

    def test_version(self):
        code, out, err = run("--version")
        self.assertEqual(code, 0, err)
        self.assertEqual(out, "rtl2fsm %s\n" % rtl2fsm.__version__)

    def test_package_styles(self):
        code, out, err = run("--json", cases.netlist(cases.CASES[0]),
                             "--styles", "package", "--standalone")
        self.assertEqual(code, 0, err)
        self.assertIn("\\usepackage{register-transfer-level}", out)
        self.assertIn("rtl_state_init={rst}", out)
        self.assertNotIn("fsm_state", out)

    def test_self_loops(self):
        netlist = cases.netlist(cases.CASES[0])
        without = run("--json", netlist)[1]
        with_loops = run("--json", netlist, "--self-loops")[1]
        self.assertEqual(without.count("loop]"), 1)
        self.assertEqual(with_loops.count("loop]"), 3)

    def test_list(self):
        code, out, err = run("--json", cases.netlist(cases.CASES[0]),
                             "--list")
        self.assertEqual(code, 0, err)
        self.assertEqual(out, "state in module ctrl: 3 states\n")

    def test_unknown_machine(self):
        code, out, err = run("--json", cases.netlist(cases.CASES[0]),
                             "--fsm", "nope")
        self.assertNotEqual(code, 0)
        self.assertIn("no state machine named 'nope'", err)

    def test_unknown_output_is_reported(self):
        code, out, err = run("--json", cases.netlist(cases.CASES[0]),
                             "--outputs", "en,nope")
        self.assertEqual(code, 0, err)
        self.assertIn("nope", err)
        self.assertIn("Outputs: en;", out)


@unittest.skipUnless(YOSYS, "Yosys is not installed")
class WithYosys(unittest.TestCase):
    def test_no_state_machine(self):
        code, out, err = run(design_path("none.v"), "--yosys", YOSYS)
        self.assertNotEqual(code, 0)
        self.assertIn("found no state machine", err)

    def test_refused_register_is_named(self):
        code, out, err = run(design_path("port_state.v"), "--yosys", YOSYS)
        self.assertNotEqual(code, 0)
        self.assertIn("did not take register 'state'", err)
        self.assertIn("--state state", err)

    def test_state_that_is_no_register(self):
        code, out, err = run(design_path("two.v"), "--yosys", YOSYS,
                             "--state", "nope")
        self.assertNotEqual(code, 0)
        self.assertIn("cannot take 'nope' as a state register", err)

    def test_same_states_as_the_netlists(self):
        """The netlists in the repository are from one Yosys version; the
        installed one must find the same machines and states."""
        for case in cases.CASES:
            with self.subTest(design=case["name"]):
                args = ["--list"] + (["--sv"] if case["sv"] else [])
                for name in case.get("force", ()):
                    args += ["--state", name]
                live = run(design_path(case["file"]), "--top", case["top"],
                           "--yosys", YOSYS, *args)
                stored = run("--json", cases.netlist(case), "--list")
                self.assertEqual(live[0], 0, live[2])
                self.assertEqual(live[1], stored[1])


OPERATORS = {"==": lambda a, b: a == b, "!=": lambda a, b: a != b,
             "<": lambda a, b: a < b, ">": lambda a, b: a > b,
             "<=": lambda a, b: a <= b, ">=": lambda a, b: a >= b}


def simulate(test, case, design):
    """Compare the extracted transitions of a design with a simulation of
    every state and every input combination."""
    sim = case["sim"]
    top, register = case["top"], case["fsm"]
    module = rtl2fsm.Module(top, design["modules"][top])
    machine = [rtl2fsm.Machine(module, name)
               for name, cell in module.cells.items()
               if cell["type"] == "$fsm" and rtl2fsm.plain(
                   cell["parameters"]["NAME"].strip()) == register][0]
    machine.find_sync_reset()
    diagram = rtl2fsm.Diagram(machine, None, True,
                              "--transfers" in case.get("options", []))
    # the rows of the diagram before they are merged into edges
    rows = []
    for state in range(len(diagram.names)):
        diagram.split([t for t in machine.transitions if t[0] == state],
                      {}, rows)
    names = [name for name, _ in diagram.targets]
    test.assertEqual(set(names), set(sim["outputs"]))
    registers = list(diagram.registered)
    test.assertEqual(set(registers), set(sim.get("registers", [])))
    sizes = {name: len(diagram.registered[name][0]) for name in registers}

    def leaf(bit, env):
        if bit in module.public:
            name, index, _ = module.public[bit]
            return (env[name] >> index) & 1
        a, op, b = re.match(r"^(\w+) (\S+) (\w+)$",
                            module.literal(bit)[0]).groups()

        def value(text):
            return int(text) if text.isdigit() else env[text]
        return int(OPERATORS[op](value(a), value(b)))

    widths = list(sim["inputs"].items())
    vectors = list(itertools.product(*[range(1 << w) for _, w in widths]))
    reset = sim["reset"]
    bench = ["`timescale 1ns/1ps", "module tb;", "reg clk = 0;"]
    bench += ["reg [%d:0] %s = 0;" % (w - 1, n) for n, w in widths]
    bench += ["reg %s = %d;" % reset]
    bench += ["wire [%d:0] %s;" % (len(dict(diagram.targets)[n]) - 1, n)
              for n in names]
    bench += ["wire [%d:0] %s;" % (sizes[n] - 1, n) for n in registers]
    bench += ["reg [%d:0] e_%s;" % (sizes[n] - 1, n) for n in registers]

    def row_for(state, vector):
        env = {n: x for (n, _), x in zip(widths, vector)}
        match = [row for row in rows if row[0] == state and
                 all(leaf(b, env) == v for b, v in row[1].items())]
        test.assertEqual(len(match), 1, (diagram.names[state], env))
        return match[0]

    def expected(name, loaded):
        """Verilog text for the value that a register must have after the
        clock edge, worked out in the test bench before the edge."""
        if loaded == rtl2fsm.HOLD:
            return "dut." + name
        if isinstance(loaded, tuple):       # a transfer: names of the module
            test.assertNotIn("?", loaded[1])
            return re.sub(r"(?<![\w.'])([A-Za-z_]\w*)", r"dut.\1", loaded[1])
        return str(loaded)
    ports = ", ".join(".%s(%s)" % (n, n) for n in ["clk", reset[0]] +
                      list(sim["inputs"]) + names + registers)
    bench += ["%s dut(%s);" % (top, ports), "initial begin"]
    # what the registered outputs hold before the clock edge: all zeros for
    # one input combination, all ones for the next
    before = {}
    for state, code in enumerate(machine.codes):
        for k, vector in enumerate(vectors):
            before[code, vector] = {n: (k % 2) * ((1 << sizes[n]) - 1)
                                    for n in registers}
            row = row_for(state, vector)
            for name in [register] + registers:
                bench.append("force dut.%s = %d; #1; release dut.%s;" % (
                    name, code if name == register else
                    before[code, vector][name], name))
            bench += ["%s = %d;" % (n, x)
                      for (n, _), x in zip(widths, vector)]
            bench.append("#1; $write(\"%d " + " ".join("%d" for _ in names) +
                         "\", %d%s);" % (code, "".join(", " + n
                                                       for n in names)))
            bench += ["e_%s = %s;" % (n, expected(n, row[3][n]))
                      for n in registers]
            bench.append("clk = 1; #1; $display(\" %d" +
                         " %d" * (2 * len(registers)) + "\", dut." + register +
                         "".join(", " + n for n in registers) +
                         "".join(", e_" + n for n in registers) +
                         "); clk = 0; #1;")
    bench += ["$finish; end", "endmodule"]

    with tempfile.TemporaryDirectory() as folder:
        source = os.path.join(folder, "tb.v")
        binary = os.path.join(folder, "tb.vvp")
        with open(source, "w") as handle:
            handle.write("\n".join(bench))
        subprocess.run(["iverilog", "-g2012", "-o", binary, source,
                        design_path(sim.get("source", case["file"]))],
                       check=True)
        lines = subprocess.run(["vvp", "-n", binary], capture_output=True,
                               text=True, check=True).stdout.split("\n")
    seen = [list(map(int, line.split())) for line in lines
            if re.match(r"^\s*\d", line)]
    test.assertEqual(len(seen), len(machine.codes) * len(vectors))
    k = 0
    for state, code in enumerate(machine.codes):
        for vector in vectors:
            row = row_for(state, vector)
            where = (diagram.names[state], dict(zip(sim["inputs"], vector)))
            want = ([code] + [row[3][n] for n in names] +
                    [machine.codes[row[2]]])
            count = len(registers)
            got, worked_out = seen[k][-2 * count:-count], seen[k][-count:]
            if count:
                # the registers have what the test bench worked out, and
                # that is the constant or the old value where one is known
                test.assertEqual(got, worked_out, where)
                seen[k] = seen[k][:-2 * count]
            for name, value in zip(registers, got):
                loaded = row[3][name]
                if loaded == rtl2fsm.HOLD:
                    test.assertEqual(value, before[code, vector][name], where)
                elif not isinstance(loaded, tuple):
                    test.assertEqual(value, loaded, where)
            test.assertEqual(seen[k], want, where)
            k += 1


@unittest.skipUnless(IVERILOG, "Icarus Verilog is not installed")
class Simulation(unittest.TestCase):
    def test_netlists(self):
        for case in cases.CASES:
            if case["sim"]:
                with self.subTest(design=case["name"]):
                    with open(cases.netlist(case)) as handle:
                        simulate(self, case, json.load(handle))

    @unittest.skipUnless(YOSYS, "Yosys is not installed")
    def test_sources(self):
        for case in cases.CASES:
            if case["sim"]:
                with self.subTest(design=case["name"]):
                    simulate(self, case, rtl2fsm.run_yosys(
                        [design_path(case["file"])], case["top"], case["sv"],
                        YOSYS, case.get("force", ())))


@unittest.skipUnless(PDFLATEX, "pdflatex is not installed")
class Latex(unittest.TestCase):
    def compile(self, *args):
        with tempfile.TemporaryDirectory() as folder:
            code, out, err = run("--standalone", "-o",
                                 os.path.join(folder, "p.tex"), *args)
            self.assertEqual(code, 0, err)
            done = subprocess.run(
                ["pdflatex", "-interaction=nonstopmode", "-halt-on-error",
                 "p.tex"], cwd=folder, capture_output=True, text=True)
            self.assertEqual(done.returncode, 0, done.stdout[-2000:])

    def test_pictures_compile(self):
        for case in cases.CASES:
            for layout in ["circle"] + (["dot"] if DOT else []):
                with self.subTest(design=case["name"], layout=layout):
                    self.compile("--json", cases.netlist(case),
                                 "--layout", layout,
                                 *case.get("options", []))


if __name__ == "__main__":
    unittest.main()
