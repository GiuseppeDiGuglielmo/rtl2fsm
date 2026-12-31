"""Checks the netlist that --datapath writes against the netlist it is made
from. Only what a bit can depend on is compared: the controller of the drawing
is a box without a function, so what it gives depends on all that it reads.
The clock is not drawn, and an enable stands for the way of a register back to
itself."""

import itertools

REGISTERS = {"$dff", "$adff"}


def graph(cells, is_register):
    """bit -> (cell name, bits that the cell reads); None for a register."""
    drivers = {}
    for name, cell in cells.items():
        ways, conn = cell["port_directions"], cell["connections"]
        reads = [bit for port, bits in conn.items()
                 if ways[port] == "input" for bit in bits]
        for port, bits in conn.items():
            if ways[port] != "input":
                for bit in bits:
                    drivers[bit] = (name, None if is_register(name) else reads)
    return drivers


def support(bits, drivers):
    """Inputs of the module and bits of registers that the bits depend on."""
    found, seen, todo = set(), set(), list(bits)
    while todo:
        bit = todo.pop()
        if not isinstance(bit, int) or bit in seen:
            continue
        seen.add(bit)
        reads = drivers.get(bit, (None, None))[1]
        if reads is None:
            found.add(bit)
        else:
            todo += reads
    return found


def check(module, drawing, state_bits=()):
    """List of differences between a module and its drawing."""
    faults = []
    for name, cell in drawing["cells"].items():
        both = set(cell["port_directions"]) ^ set(cell["connections"])
        if both:
            faults.append("%s: ports without bits: %s" % (name, both))
    registers = {n for n, c in module["cells"].items()
                 if c["type"] in REGISTERS}
    before = graph(module["cells"], lambda name: name in registers)
    after = graph(drawing["cells"], lambda name: name in registers)
    read = set(itertools.chain(
        *(bits for cell in drawing["cells"].values()
          for port, bits in cell["connections"].items()
          if cell["port_directions"][port] == "input"),
        *(port["bits"] for port in drawing["ports"].values()
          if port["direction"] == "output")))
    inputs = set(itertools.chain(*(
        port["bits"] for port in module["ports"].values()
        if port["direction"] == "input")))
    last = max((bit for cell in module["cells"].values()
                for bits in cell["connections"].values()
                for bit in bits if isinstance(bit, int)), default=0)
    for bit in read:
        # a bit that nothing drives in the module either is no fault
        if isinstance(bit, int) and bit not in after and \
                bit not in inputs and (bit in before or bit > last):
            faults.append("nothing drives bit %d" % bit)

    clocks = set(itertools.chain(*(
        cell["connections"].get("CLK", ()) for cell in
        module["cells"].values())))
    hidden = clocks | set(state_bits)
    box = drawing["cells"].get("$controller")
    given, taken = set(), set()
    if box:
        for port, bits in box["connections"].items():
            (taken if box["port_directions"][port] == "input"
             else given).update(bits)
        taken = support(taken, after)

    def same(what, old, new, held=()):
        old = support(old, before) - hidden
        reached, todo = set(), list(new)
        while todo:                    # does it read the controller?
            bit = todo.pop()
            if isinstance(bit, int) and bit not in reached:
                reached.add(bit)
                todo += after.get(bit, (None, None))[1] or []
        new = support(new, after) - hidden
        missing = old - new - set(held)
        extra = new - old - (taken if reached & given else set())
        if missing or extra:
            faults.append("%s: missing %s, too many %s" % (
                what, sorted(missing), sorted(extra)))

    for name, port in module["ports"].items():
        if port["direction"] != "input":
            same("output " + name, port["bits"],
                 drawing["ports"][name]["bits"])
    for name in registers & set(drawing["cells"]):
        old = module["cells"][name]["connections"]
        new = drawing["cells"][name]["connections"]
        held = old["Q"] if "EN" in new else ()
        same("register " + drawing["cells"][name]["type"],
             old["D"] + old.get("ARST", []),
             new["D"] + new.get("EN", []) + new.get("ARST", []), held)
        if "EN" not in new:
            loops = set(old["Q"]) & support(old["D"], before)
            if loops - support(new["D"], after):
                faults.append("register %s keeps its value, and the drawing "
                              "does not show it" % name)
    return faults
