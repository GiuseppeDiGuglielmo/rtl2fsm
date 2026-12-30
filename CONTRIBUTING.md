# Contributing

Thank you for looking. The tool is young and has known gaps, and each gap is an [open issue](https://github.com/GiuseppeDiGuglielmo/rtl2fsm/issues). Pull requests from people and from AI coding agents are both welcome.

## The short version

1. Pick an issue, or open one for a bug or an idea. Comment on it so that others know you are working on it.
2. Fork, make a branch, change `rtl2fsm.py`.
3. Run the tests: `python3 -m unittest discover tests -v`. They need only Python; more of them run if Yosys, Icarus Verilog, Graphviz and pdflatex are installed. For a change to how conditions or outputs are worked out, also run `python3 tests/fuzz.py`.
4. Open a pull request that says what you ran and what you did not. If the pictures change, attach them.

[AGENTS.md](AGENTS.md) has the commands, the rules for a change, and a map of the code. It is written for coding agents, and it is also the detailed guide for people.

## Reporting a bug

The most useful report is a small Verilog file and the command you ran. If the picture is wrong, say what you expected to see. If Yosys finds no state machine in your design, include the output of `--list`.

## A design that does not draw well

Pictures with overlapping labels or crossing edges are bugs. Attach the Verilog file, or the netlist from `yosys -p "read_verilog -pwires file.v; hierarchy -auto-top; proc; opt_clean; fsm_detect -ignore-self-reset; fsm_extract; fsm_opt; opt_clean; fsm_opt; write_json file.json"` if you cannot share the source.

## Making a release (maintainer)

1. Set `__version__` in `rtl2fsm.py`, and rename "Unreleased" in `CHANGELOG.md` to that version.
2. Push, and wait for the tests.
3. Publish a release on GitHub with the tag `v` and the version, such as `v0.5.0`. The `publish` workflow checks the version, builds the package and uploads it to PyPI. A version on PyPI cannot be replaced.

## License

By contributing you agree that your contribution is under the [MIT license](LICENSE) of the project.
