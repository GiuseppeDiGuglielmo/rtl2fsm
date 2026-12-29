# rtl2fsm

Draws the state machines of a Verilog or SystemVerilog design as TikZ pictures for LaTeX, or as Graphviz or Mermaid diagrams.

It runs [Yosys](https://github.com/YosysHQ/yosys) to find and extract the state machines, then writes one diagram per machine: named states, transitions labelled with their conditions, and Moore and Mealy outputs. The TikZ output is ordinary code that you can paste into a paper or a slide and edit by hand.

With `--transfers` it also writes what each state does to the registers of the datapath, such as `a <= a - b`. The datapath itself is not drawn as a schematic; see [what is missing](#what-is-missing).

## Example

[`tests/designs/ctrl.v`](tests/designs/ctrl.v) is the controller of an accumulator:

```verilog
localparam [1:0] IDLE = 2'd0, RUN = 2'd1, DONE = 2'd2;
...
case (state)
	IDLE: begin
		en = 1'b1;
		if (start) next = RUN;
	end
	RUN: begin
		if (eq) next = DONE;
		else begin en = 1'b1; sel = 1'b1; end
	end
	DONE: if (!start) next = IDLE;
endcase
```

```
python3 rtl2fsm.py tests/designs/ctrl.v --standalone -o ctrl.tex
pdflatex ctrl.tex
```

<img src="docs/ctrl.png" width="320" alt="State diagram with the states IDLE, RUN and DONE">

The picture is this code:

```latex
\begin{tikzpicture}[>=Stealth, thick, font=\sffamily]
	\node[fsm_state] (idle) at (0,1.96) {IDLE\\en};
	\node[fsm_state] (run) at (1.7,-0.98) {RUN};
	\node[fsm_state] (done) at (-1.7,-0.98) {DONE};
	\draw[fsm_init] ([yshift=0.6cm]idle.north) node[anchor=south] {rst} -- (idle.north);
	\path[fsm_transition]
	(idle) edge node {start} (run)
	(run) edge[out=330, in=300, loop] node[anchor=135] {!eq / en, sel} (run)
	(run) edge node {eq} (done)
	(done) edge node {!start} (idle);
\end{tikzpicture}
```

A larger machine, the UART receiver in [`tests/designs/uart.v`](tests/designs/uart.v), placed by Graphviz:

<img src="docs/uart.png" width="520" alt="State diagram of a UART receiver with six states">

With `--format mermaid` the same machine is a diagram that GitHub and many wikis draw from text:

```mermaid
stateDiagram-v2
	s_idle : IDLE / en
	s_run : RUN
	s_done : DONE
	[*] --> s_idle : rst
	s_idle --> s_run : start
	s_run --> s_run : !eq / en, sel
	s_run --> s_done : eq
	s_done --> s_idle : !start
```

## Register transfers

[`tests/designs/gcd.v`](tests/designs/gcd.v) has its controller and its datapath in one module. With `--transfers` the registers that are loaded with data are written where they are loaded, in the state or on the transition:

```
python3 rtl2fsm.py tests/designs/gcd.v --transfers --standalone -o gcd.tex
```

<img src="docs/gcd.png" width="420" alt="State diagram of a GCD circuit with the register transfers a <= a - b and b <= b - a in its states">

## Install

The tool is one Python file with no Python dependencies. Copy `rtl2fsm.py` and run it with `python3`, or install the `rtl2fsm` command with pip:

```
pip install git+https://github.com/GiuseppeDiGuglielmo/rtl2fsm
```

- **Python 3** and **Yosys** are required.
- **Graphviz** is needed only for the `dot` layout of the TikZ pictures, and to draw the files of `--format dot`.
- **LaTeX with TikZ** compiles the pictures.

It was developed with Python 3.12, Yosys 0.69 and TeX Live 2025, and the tests also pass with Yosys 0.33 and 0.52. The oldest versions that work are [not known yet](https://github.com/GiuseppeDiGuglielmo/rtl2fsm/issues/10).

## Use

```
python3 rtl2fsm.py [options] file.v ...
```

| Option | Meaning |
| --- | --- |
| `-o FILE` | Output file. The default is the standard output. |
| `--standalone` | Writes a complete document, not only the picture. |
| `--top MODULE` | Top module of the design. |
| `--sv` | Reads the files as SystemVerilog. |
| `--list` | Lists the state machines that were found and stops. |
| `--state NAME` | Takes this register as a state register although Yosys does not. `NAME` or `MODULE.NAME`; can be given more than once. See [below](#when-no-state-machine-is-found). |
| `--fsm NAME` | Draws only the machine with this state register. |
| `--outputs A,B` | Signals to draw as outputs. The default is every named signal that depends only on the state and on conditions. |
| `--transfers` | Also writes the registers that are loaded with data, such as `a <= a - b`. |
| `--self-loops` | Also draws the transitions that stay in a state and set no output. |
| `--format NAME` | `tikz` (default), `dot` for a Graphviz file, or `mermaid` for a Mermaid state diagram. The three options below are for `tikz` only. |
| `--layout NAME` | `circle`, `row`, `column` or `dot`. The default is a circle up to four states and `dot` above that. |
| `--styles NAME` | `inline` (default): the output defines the three styles it uses and needs only TikZ. `package`: the output uses the styles of the [register-transfer-level](https://github.com/lukasrumpel/register-transfer-level) LaTeX package. |
| `--json FILE` | Reads a netlist that Yosys already wrote and does not run Yosys. |
| `--yosys PATH` | Yosys executable, if it is not on the `PATH`. |
| `--version` | Prints the version. |

Without `--standalone` the output starts with the `\usetikzlibrary` and `\tikzset` lines that the pictures need. Put them in your preamble once.

## What the picture shows

- **States** have the name of the parameter or enum value that holds their code, or `S<code>` if there is none.
- **Conditions** are written with the signals they read: a named signal, or a comparison such as `a == b`. `!` is not, `&` is and, `|` is or.
- **Outputs** are written in a state if they are set on every transition that leaves it (Moore), and after a slash on the transition otherwise (Mealy). Outputs that are not listed are 0.
- **Registered outputs** are written as `name <= value` where the machine loads them with a constant. Where such a register is not listed it keeps its value; a register that is loaded in every cycle is listed only where the value is not 0.
- **Register transfers** (`--transfers`) are written in the same way for the registers that are loaded with data: a signal, an expression such as `a - b`, or a concatenation such as `{rx, data[7:1]}`. A machine with counters gets long labels; `--outputs A,B` chooses what is written.
- **Reset**: a synchronous reset is the arrow into the reset state, not a transition out of every state.
- **Self-loops** that set no output are left out unless you ask for them.

The `circle`, `row` and `column` layouts write edges such as `(idle) edge node {start} (run)` that are easy to change by hand. The `dot` layout writes fixed coordinates for the states and the curves.

## When no state machine is found

Yosys is cautious about what it takes as a state register. It refuses, for example, a register that is also an output port of the module, and it does not look at a register of one bit. The script then says which register Yosys refused and why, and `--state NAME` draws it anyway:

```
python3 rtl2fsm.py tests/designs/port_state.v --state state
```

`--list` also names the registers that were refused.

## What is missing

These are known gaps. Each one has an issue with a description of the problem, where to look in the code, and how to tell that it is done.

- [#3](https://github.com/GiuseppeDiGuglielmo/rtl2fsm/issues/3) Conditions are not minimised, and there is no `else` label.
- [#11](https://github.com/GiuseppeDiGuglielmo/rtl2fsm/issues/11) The datapath is not drawn as a schematic. `--transfers` writes what each state does to the registers as text.
- [#6](https://github.com/GiuseppeDiGuglielmo/rtl2fsm/issues/6) VHDL is not supported directly.
- [#7](https://github.com/GiuseppeDiGuglielmo/rtl2fsm/issues/7) Machines in submodules are named without their instance path, and a module with several instances is drawn once.
- [#8](https://github.com/GiuseppeDiGuglielmo/rtl2fsm/issues/8) There is no way to pin a state to a position, and large machines need Graphviz: in the `row` and `column` layouts their labels can end up on an edge.
- [#10](https://github.com/GiuseppeDiGuglielmo/rtl2fsm/issues/10) The oldest Yosys and Python versions that work are not known.

## Contributing

Help is welcome, from people and from AI coding agents. Pick an issue, say on it that you are working on it, and open a pull request. [CONTRIBUTING.md](CONTRIBUTING.md) has the short version and [AGENTS.md](AGENTS.md) has the commands, the rules and a map of the code.

## How it works

1. Yosys reads the design and runs `proc; opt_clean; fsm_detect -ignore-self-reset; fsm_extract; fsm_opt`. Each state machine becomes one `$fsm` cell with a transition table, and the rest of the design stays as a netlist.
2. The script reads the transition table, and names the states from the parameters and enum values that Yosys keeps.
3. The inputs of the `$fsm` cell are internal nets. The script follows the netlist back from them to signals with names and to comparisons, and writes the conditions with those.
4. For the outputs it evaluates the netlist with 0, 1 and "unknown" for each state and condition, and keeps the signals whose value is then decided.
5. It places the states, routes the edges, places the labels so that they do not overlap, and writes the TikZ code.

## Tests

```
python3 -m unittest discover tests -v
```

The tests compare the TikZ, Graphviz and Mermaid output of twelve test cases with stored files, and simulate eight of them with Icarus Verilog for every state and input combination to check that the extracted transitions, outputs, registered outputs and register transfers are right. Tests whose tools are not installed are skipped; the picture tests need only Python.

## Related

The tool started as a script for the [register-transfer-level](https://github.com/lukasrumpel/register-transfer-level) LaTeX package, which draws datapaths. With `--styles package` the state machine and a hand-drawn datapath share one look. That mode needs the state machine styles proposed for the package in [pull request 17](https://github.com/lukasrumpel/register-transfer-level/pull/17), which are not in a release yet.

## License

[MIT](LICENSE)
