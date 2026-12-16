from pathlib import Path

root = Path(__file__).resolve().parent / "cases"
names = []
def case(name, body, prediction):
    names.append((name, prediction))
    (root / f"{name}.pank").write_text(
        "fn calculate() -> usize {\n    " + body +
        "\n}\nfn main() -> unit {\n    let observed = calculate();\n"
        "    observed;\n    unit\n}\n")

single = """loop (needle = usize(2)) {
        let read = needle;
        let delta = read - usize(2);
        if (needle < usize(4)) { continue(needle + usize(1)); }
        else { break delta; }
    }"""
case("solo", single, "old Draft 0/0; native 2 after three subtractions")
def multiple(order, *, broken=False, later="phase", second=False, local_guard=False):
    seeds = {"needle": "usize(2)", "phase": "usize(21)", "spare": "usize(67)"}
    def actual(new_needle, new_phase):
        args = {"needle": new_needle, "phase": new_phase, "spare": "spare"}
        return ", ".join(args[key] for key in order)
    params = ", ".join(f"{key} = {seeds[key]}" for key in order)
    guard = "        assert(needle >= usize(2));\n" if local_guard else ""
    check_second = "        let independent = phase - usize(1);\n        independent;\n" if second else ""
    peer = "phase == usize(57) && spare == usize(67)" if "spare" in order else "phase == usize(57)"
    operand = "needle" if later == "needle" else ("needle" if later == "phase" else later)
    extra = "usize(1)" if broken else "needle + usize(1)"
    return f"""loop ({params}) {{
{guard}        let read = {operand};
        let delta = read - usize(2);
{check_second}        if (needle < usize(4)) {{
            if (phase < usize(24)) {{ continue({actual("needle + usize(1)", "phase + usize(7)")}); }}
            else {{ continue({actual(extra, "usize(57)")}); }}
        }} else {{
            if ({peer}) {{ break delta; }}
            else {{ break usize(91); }}
        }}
    }}"""

case("tracked-first", multiple(("needle", "phase"), later="needle"), "after repair 0/0; native 2, both Continue sites")
case("tracked-second", multiple(("phase", "needle"), later="needle"), "after repair 0/0; native 2; reordered args")
case("tracked-middle", multiple(("spare", "needle", "phase"), later="needle"), "after repair 0/0; native 2; two independent auxiliaries")
case("locally-guarded", multiple(("phase", "needle"), later="needle", local_guard=True), "all pins 0/0; native 2 without induction")
case("wrong-slot", multiple(("phase", "needle"), later="needle", second=True), "no second slot fact; CHECK rejects")
case("broken-second-slot", multiple(("phase", "needle"), later="needle", broken=True), "reaches one invalid actual for tracked slot; CHECK rejects")
local = """loop (needle = usize(1), observer = PAD) {
        if (needle >= usize(1)) {
            let snapped = needle;
            let delta = snapped - usize(1);
            if (needle < usize(3)) { continue(needle + usize(1), ACTUAL); }
            else { break delta; }
        } else { break usize(0); }
    }"""
for name, pad, actual in (("unit-mixed", "unit", "unit"),
                          ("u16-mixed", "u16(0)", "observer"),
                          ("usize-local-guard", "usize(0)", "observer")):
    case(name, local.replace("PAD", pad).replace("ACTUAL", actual),
         {"unit-mixed": "base 3/3; old candidate may accept CHECK only",
          "u16-mixed": "older header refuses 3/3",
          "usize-local-guard": "all pins 0/0; native 2"}[name])
(root.parent / "predictions.tsv").write_text("".join(f"{name}\t{expected}\n" for name, expected in names))
