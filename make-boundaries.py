import json
from pathlib import Path

out = Path("boundaries")
out.mkdir()
cases = {}
def add(name, source, status, expected, trace=None):
    (out / (name + ".nl")).write_text(source)
    row = {"language": status, "expected": expected}
    if trace is not None:
        row["trace"] = trace
    cases[name] = row

root = Path("cases/root-middle-two-copy-two-exits.nl").read_text()
owner_only = Path("cases/return-only-after-recurrence.nl").read_text()
unchanged = owner_only.replace(
"""        let Carry { phase, domain } = slot;
        if (n < usize(2)) {
            continue(Carry { phase: u8(112), domain: domain }, n + usize(1));
        } else {
            assert(phase == u8(112));""",
"""        if (n < usize(2)) {
            continue(slot, n + usize(1));
        } else {
            let Carry { phase, domain } = slot;
            assert(phase == u8(7));""")
add("return-only-unchanged-owner", unchanged, "accept",
    "same reachable Return and same Domain close, with untouched whole carry", {"0":""})
add("return-only-copy", """fn calc() -> usize {
    loop (n = usize(0)) {
        if (n < usize(2)) { continue(n + usize(1)); }
        else { return usize(132); }
    }
}
fn main() -> unit { let returned = calc(); assert(returned == usize(132)); }
""", "accept", "pure Copy loop with no Break and one terminating Return", {"0":""})
add("return-only-owner-single-slot", owner_only.replace(
    "phase: u8", "phase: usize").replace("phase: u8(7)","phase: usize(0)").replace(
    "loop (slot = start, n = usize(0))","loop (slot = start)").replace(
    "if (n < usize(2))", "if (phase < usize(2))").replace(
    "phase: u8(112), domain: domain }, n + usize(1)","phase: phase + usize(1), domain: domain }").replace(
    "phase == u8(112)", "phase == usize(2)"),
    "accept", "one owner parameter reenacts #2630-style single-slot transformation, zero Break", {"0":""})
add("fall-through-copy", """fn main() -> unit {
    loop (n = usize(1)) { assert(n == usize(1)) }
}
""", "reject", "explicit negative for the loop fall-through rule, without owner analysis")
add("zero-normal-recurrence", """struct Carry { phase: u8, domain: LifetimeDomain }
fn main() -> unit {
    let start = Carry { phase: u8(7), domain: lifetime_domain() };
    loop (n = usize(1), slot = start) {
        let Carry { phase, domain } = slot;
        continue(n, Carry { phase: u8(9), domain: domain });
    }
}
""", "compile-only", "no normal exit and no obligations leave the unchanged Domain loop. It is intentionally nonterminating.")
add("fall-through-owner-recurrence", """struct Carry { phase: u8, domain: LifetimeDomain }
fn main() -> unit {
    let start = Carry { phase: u8(7), domain: lifetime_domain() };
    loop (n = usize(0), slot = start) {
        let Carry { phase, domain } = slot;
        if (n < usize(2)) {
            continue(n + usize(1), Carry { phase: u8(9), domain: domain });
        } else {
            finalize_domain(domain)
        }
    }
}
""", "reject", "owner recurrence's normal fall-through after closing the Domain is invalid")
after = root.replace(
    "let packed = Ticket { turn: usize(3), home: governing, address: ptr0, backing: allocation };",
    """let unrelated = lifetime_domain();
            let packed = Ticket { turn: usize(3), home: unrelated, address: ptr0, backing: allocation };""")
add("wrong-governing-domain-at-entry", after, "reject",
    "actual governing Domain does not agree with the wrapper Domain despite a matching pointer/Allocation")
(out / "oracle.json").write_text(json.dumps(cases, indent=2) + "\n")
