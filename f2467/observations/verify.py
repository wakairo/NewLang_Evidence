"""Local Track F matrix, run against an already-built fixed candidate."""
import hashlib
import json
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent.parent
CANDIDATE = ROOT / "candidate"
PRIOR = ROOT / "prior-evidence/f2467"
OBS = ROOT / "observations"
INPUTS = OBS / "inputs"
GENERATED = OBS / "generated"
BINARIES = ROOT / "native"
COMPILER = ROOT / "build/newlangc"
HOST = "/usr/bin/gcc-14"
TRACE = CANDIDATE / "tests/p2429/trace.c"
OWNERS = [(0, 0, "A1 A2 F1 F2"), (1, 0, "N1"), (2, 0, "A1 N2 F1")]
LINKS = [(0, 0, "A1 F1 A2 A3 F3 F2"), (1, 0, "N1 A2 A3 F3 F2"),
         (1, 1, "N1 N2"), (2, 0, "A1 F1 N2"), (2, 1, "A1 F1 N2"),
         (3, 0, "A1 F1 A2 N3 F2"), (3, 1, "A1 F1 A2 N3 F2")]
SINGLE = [(0, 0, "A1 F1"), (1, 0, "N1")]
ORDER = [(0, 0, "A1 A2 F2 F1"), (1, 0, "N1 A2 F2"), (1, 1, "N1 N2"),
         (2, 0, "A1 N2 F1"), (2, 1, "A1 N2 F1")]


def replace(text, literal, replacement):
    assert text.count(literal) == 1, literal
    return text.replace(literal, replacement)


def command(*args, env=None):
    return subprocess.run(args, capture_output=True, env=env, timeout=45)


def status(result, preserve_stdout=True):
    return {"exit": result.returncode,
            "stdout": result.stdout.decode() if preserve_stdout else
                {"bytes": len(result.stdout), "sha256": hashlib.sha256(result.stdout).hexdigest()},
            "stderr": result.stderr.decode()}


def archival(name):
    manifest = json.loads((PRIOR / "MANIFEST.json").read_text())
    key = "inputs/" + name + ".nl"
    match = next(item for item in manifest["files"] if item["path"] == key)
    content = (PRIOR / key).read_bytes()
    assert len(content) == match["bytes"] and hashlib.sha256(content).hexdigest() == match["sha256"]
    return content.decode()


def cases():
    direct = archival("direct-owner")
    relay_tail = (CANDIDATE / "tests/p2463/transfer.nl").read_text()
    relay_function = (
        "fn forward_release(owner: Allocation, life: LifetimeDomain, p: ptr<Cell>) -> unit {\n"
        "    release(life, p, owner)\n"
        "}\n\n"
    )
    for name, kind, source, base in [
        ("direct-tail", "return", direct, "direct"),
        ("direct-return-call", "return", replace(direct, "    finalize_domain(life)\n",
                                                 "    return finalize_domain(life);\n"), "direct"),
        ("direct-statement-return-unit", "return", archival("direct-owner-explicit-return"), "direct"),
        ("relay-tail", "return", relay_tail, "relay"),
        ("relay-return-call", "return", archival("relay-return-call"), "relay"),
        ("relay-statement-return-unit", "return", archival("relay-statement-return"), "relay"),
        ("relay-terminal-return-unit", "return", archival("terminal-literal-return"), "relay"),
        ("relay-terminal-return-call", "return", archival("terminal-return-finalize"), "relay"),
        ("relay-caller-failure-return", "return", archival("explicit-failure-return"), "relay"),
    ]:
        if name != "relay-caller-failure-return":
            normalized = (source.replace("    return finalize_domain(life);\n", "    finalize_domain(life)\n")
                          .replace("    finalize_domain(life);\n    return unit;\n", "    finalize_domain(life)\n")
                          .replace("    return release(life, p, owner);\n", "    release(life, p, owner)\n")
                          .replace("    release(life, p, owner);\n    return unit;\n",
                                   "    release(life, p, owner)\n"))
            if base == "direct":
                assert normalized == direct, name
            else:
                assert normalized == relay_tail and relay_function in normalized, name
        yield name, kind, source, OWNERS, None, False

    for name in ("wrong-original-allocation", "wrong-original-domain"):
        pointer_call = "forward_release(first_owner, first_life, first);"
        if name.endswith("allocation"):
            changed = replace(relay_tail, pointer_call, pointer_call.replace("first_owner", "second_owner"))
            diagnostic = "P4-ALLOCATION-MISMATCH"
        else:
            changed = replace(relay_tail, pointer_call, pointer_call.replace("first_life", "second_life"))
            diagnostic = "P3-DOMAIN-MISMATCH"
        yield name, "return", changed, [], diagnostic, False

    # The first allocation selects the result expected from the second trial.
    mixed = """fn classify() -> u8 {
    match try_allocate_one<u8>() {
        None => { return u8(19); },
        Some(grant) => {
            let OneBacking { allocation, raw } = grant;
            deallocate(allocation, raw);
            u8(71)
        },
    }
}
fn main() -> unit {
    let expect = match try_allocate_one<u16>() {
        None => { u8(19) },
        Some(grant) => {
            let OneBacking { allocation, raw } = grant;
            deallocate(allocation, raw);
            u8(71)
        },
    };
    let actual = classify();
    assert(actual == expect)
}
"""
    yield "result-and-return", "return", mixed, [(0, 0, "A1 F1 A2 F2"), (1, 1, "N1 N2")], None, False

    links = (CANDIDATE / "tests/p2469/selected_link.nl").read_text()
    choice = """if (pick) {
                        Option<ptr<Record>>::Some(left)
                    } else {
                        Option<ptr<Record>>::Some(right)
                    }"""
    assert choice in links
    match = """match route {
                        First => { Option<ptr<Record>>::Some(right) },
                        Second => { Option<ptr<Record>>::Some(left) },
                    }"""
    swapped = replace(replace(links, choice, match),
                      "if (pick) { u8(61) } else { u8(173) }",
                      "if (pick) { u8(173) } else { u8(61) }")
    incoming = replace(links, choice, replace(choice, "Option<ptr<Record>>::Some(left)",
        """loan_read(shared) { |stable|
                            let preceding = ref_from_ptr(read, right, stable);
                            read(preceding@next)
                        }"""))
    absent = replace(replace(links, choice, replace(choice, "Option<ptr<Record>>::Some(right)",
                                                    "Option<ptr<Record>>::None")),
                     "else { u8(173) }", "else { u8(0) }")
    for name, source in (("link-if", links), ("link-match-swapped", swapped),
                         ("link-field", incoming), ("link-none", absent)):
        yield name, "link", source, LINKS, None, False
    borrowed_read = "let node = ref_from_ptr(read, target, stable);\n                                read(node@amount)"
    helper = (
        "fn inspect(stable: ref<read,LifetimeDomain>, target: ptr<Record>) -> u8 {\n"
        "    let node = ref_from_ptr(read, target, stable);\n"
        "    read(node@amount)\n}\n\n"
    )
    through_call = replace(replace(links, borrowed_read, "inspect(stable, target)"),
                           "fn main()", helper + "fn main()")
    yield "link-ordinary-read-call", "link", through_call, LINKS, None, False

    sums = CANDIDATE / "tests/p2468"
    for name in ["trial", "ordered", "domain", "ticket", "borrowed"]:
        yield "sum-" + name, "outcome" if name in ("trial", "ordered") else "domain", (
            sums / (name + ".nl")).read_text(), ORDER if name == "ordered" else SINGLE, None, False
    order = (sums / "ordered.nl").read_text()
    pending = replace(replace(order, "fn sequence()", "fn sequence(stop: bool)"),
                      "    let ready = carried;",
                      "    if (stop) { return unit; } else { unit };\n    let ready = carried;")
    yield "outcome-exit-while-pending", "outcome", replace(pending, "sequence() }",
        "sequence(true) }"), [], "ALLOCATED-LIVE-OUTCOME", False
    parallel = replace(order, "    match try_allocate_one<u16>() {",
        "    let independent = try_allocate_one<u16>();\n    match independent {")
    yield "two-pending-outcomes", "outcome", parallel, ORDER, None, True

    borrow = (sums / "borrowed.nl").read_text()
    pass_ticket = """fn pass_ticket(ticket: Ticket) -> Ticket {
    let moved = ticket;
    return moved;
}

"""
    through_call = replace(replace(borrow, "fn main()", pass_ticket + "fn main()"),
        "    let moved = packed;", "    let moved = pass_ticket(packed);")
    yield "domain-live-through-call", "domain", through_call, SINGLE, None, True
    relay = """fn relay_ticket(ticket: Ticket) -> Ticket {
    return pass_ticket(ticket);
}

"""
    with_relay = replace(replace(through_call, "fn main()", relay + "fn main()"),
        "    let moved = pass_ticket(packed);", "    let moved = relay_ticket(packed);")
    yield "domain-live-through-relay", "domain", with_relay, SINGLE, None, True
    payload_read = """match loaned {
                    Held(stable) => {
                        let r = ref_from_ptr(read, p, stable);
                        assert(read(r) == u8(83))
                    },
                }"""
    payload = replace(borrow, "match loaned { Held(_) => { unit }, }", payload_read)
    yield "domain-named-payload-observation", "domain", payload, SINGLE, None, True


def verify(name, kind, source, traces, diagnostic, explore):
    path = INPUTS / (name + ".nl")
    path.write_text(source)
    target = GENERATED / (name + ".c")
    absent = GENERATED / ("absent-" + name + ".c")
    sentinel = b"/* previous C output */\n"
    target.write_bytes(sentinel)
    inode_before = (target.stat().st_ino, target.stat().st_mtime_ns)
    check = command(COMPILER, "--check", path)
    named = command(COMPILER, "--emit-c17-to", target, path)
    stdout = command(COMPILER, path)
    row = dict(case=name, category=kind, exploratory=explore, diagnostic=diagnostic,
               check=status(check), named=status(named), stdout=status(stdout, bool(stdout.returncode)))
    if named.returncode:
        fail_absent = command(COMPILER, "--emit-c17-to", absent, path)
        row["absent"] = status(fail_absent)
        row["named_preserved"] = (target.read_bytes() == sentinel and
            (target.stat().st_ino, target.stat().st_mtime_ns) == inode_before)
        row["absent_preserved"] = not absent.exists()
        target.unlink()
        if diagnostic:
            row["meets_expected"] = all(r.returncode == 3 and not r.stdout and
                ("[" + diagnostic + "]").encode() in r.stderr
                for r in (check, named, stdout, fail_absent))
            row["meets_expected"] &= row["named_preserved"] and row["absent_preserved"]
        return row
    row["byte_equal"] = target.read_bytes() == stdout.stdout
    row["native"] = []
    good = (not check.returncode and not check.stdout and not check.stderr and not named.stdout and
            not named.stderr and not stdout.returncode and not stdout.stderr and row["byte_equal"])
    for opt in ("-O0", "-O2"):
        binary = BINARIES / (name + opt)
        host = command(HOST, "-std=c17", "-Wall", "-Wextra", "-Wpedantic", "-Werror", opt,
                       "-fno-builtin-malloc", "-fno-builtin-free", target, TRACE,
                       "-Wl,--wrap=malloc,--wrap=free", "-o", binary)
        item = {"optimization": opt, "host": status(host), "trials": []}
        row["native"].append(item)
        good &= not host.returncode and not host.stdout and not host.stderr
        if host.returncode:
            continue
        for fail, later, expected in traces:
            ran = command(binary, env=dict(os.environ, P2429_FAIL=str(fail), P2429_LATER=str(later)))
            item["trials"].append({"failure": fail, "later": later, "expected": expected, **status(ran)})
            good &= ran.returncode == 0 and not ran.stderr and ran.stdout.decode().strip() == expected
    row["meets_expected"] = bool(good and diagnostic is None)
    return row


if __name__ == "__main__":
    for directory in (INPUTS, GENERATED, BINARIES):
        directory.mkdir(exist_ok=True)
    rows = []
    for entry in cases():
        row = verify(*entry)
        rows.append(row)
        print(row["case"], row["check"]["exit"], row["named"]["exit"],
              row.get("meets_expected", "exploratory"),
              (row["check"]["stderr"] or row["named"]["stderr"]).strip(), flush=True)
    (OBS / "independent-matrix.json").write_text(json.dumps(rows, indent=2) + "\n")
    if any(not row.get("meets_expected") for row in rows if not row["exploratory"]):
        raise SystemExit("A required matrix case needs investigation")
