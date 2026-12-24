"""Track F review of fixed Compiler and baseline builds, using public input."""
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import subprocess

OBS = Path(__file__).resolve().parent
ROOT = OBS.parent
INPUTS = OBS / "inputs"
GENERATED = OBS / "generated"
NATIVE = ROOT / "native"
CANDIDATE = ROOT / "build/newlangc"
BASE = ROOT / "baseline-build/newlangc"
CLANG_PREFIX = ROOT / "tools/clang/usr/lib"
HOSTS = {"gcc": Path("/usr/bin/gcc-14"),
         "clang": CLANG_PREFIX / "llvm-19/bin/clang"}
HOST_ENV = {**os.environ, "LD_LIBRARY_PATH": str(CLANG_PREFIX / "x86_64-linux-gnu")}
TRACE = OBS / "trace.c"
H1 = "405aec59863fb8b1253591bd26963389aa212c8bd18d99d56cdfed209d8108bd"
H2 = "1864c5b580688f160fbe271de2bf8de8d9acf613ade87369b808c8399a4965e8"


@dataclass
class Case:
    name: str
    source: str
    sizes: tuple = ()
    finishes: tuple = ()
    diagnostic: str | None = None
    exploratory: bool = False


def replace(source, before, after):
    assert source.count(before) == 1, before
    return source.replace(before, after)


def original(name, sha):
    raw = (INPUTS / f"{name}.nl").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == sha, name
    return raw.decode()


def cases():
    s1x = original("S1x", H1)
    first = "    match try_allocate_one<u8>() {"
    second = "    let second = try_allocate_one<u32>();\n    match second {"
    bound_first = "    let first = try_allocate_one<u8>();\n    match first {"
    both_bound = replace(s1x, first, bound_first)
    prefix, matched, suffix = s1x.partition(second)
    assert matched and prefix.endswith("    };\n")
    helper = (prefix.replace("fn main()", "fn release_octet()").removesuffix(";\n")
              + "\n}\n\nfn main() -> unit {\n    release_octet();\n" + second + suffix)
    aligned = "struct Quartet { a: u8, b: u8, c: u8, d: u8, }\n\n"
    for name, source, sizes in (
        ("S1x", s1x, (1, 4)),
        ("direct-both", replace(s1x, second, "    match try_allocate_one<u32>() {"), (1, 4)),
        ("same-type", replace(s1x, "<u8>", "<u32>"), (4, 4)),
        ("first-bound", replace(both_bound, second, "    match try_allocate_one<u32>() {"), (1, 4)),
        ("both-bound", both_bound, (1, 4)),
        ("reverse-types", replace(replace(both_bound, bound_first,
            bound_first.replace("<u8>", "<u32>")), second, second.replace("<u32>", "<u8>")), (4, 1)),
        ("same-layout-distinct-types", replace(replace(both_bound, "<u8>", "<u32>"),
            second, second.replace("<u32>", "<i32>")), (4, 4)),
        ("same-size-distinct-align", aligned + replace(replace(both_bound, "<u8>", "<u32>"),
            second, second.replace("<u32>", "<Quartet>")), (4, 4)),
        ("first-in-call", helper, (1, 4)),
    ):
        yield Case(name, source, sizes, (1, -1, 2, -2))
    order = (ROOT / "candidate/tests/p2468/ordered.nl").read_text()
    yield Case("let-before-other-trial", order, (1, 2), (1, 2, -2, -1))
    mismatch = replace(suffix, "            deallocate(allocation, raw)",
                       "            let wrongly_sized = into_slot<u8>(raw);\n"
                       "            deallocate(allocation, erase_slot<u8>(wrongly_sized))")
    yield Case("second-wrong-storage-size", prefix + second + mismatch,
               diagnostic="P4-SLOT-SIZE")
    overlapping = replace(replace(both_bound, second, "    match second {"),
                          bound_first, "    let second = try_allocate_one<u32>();\n" + bound_first)
    yield Case("overlapping-bound-outcomes", overlapping, (4, 1), (1, 2, -2, -1),
               exploratory=True)

    s2x = original("S2x", H2)
    yield Case("S2x", s2x)
    yield Case("borrowed-wildcard", replace(s2x, "Full(inside)", "Full(_)"))
    n4 = replace(s2x, "Full(life) => { finalize_domain(life) }", "Full(_) => { unit }")
    yield Case("n4-public-purpose", n4, diagnostic="P6-PAYLOAD-DISCARD")
    consume = replace(s2x, "        match view {",
                      "        let premature = keeper;\n        match view {")
    yield Case("consume-under-parent-loan", consume, diagnostic="P3-REF-CONFLICT")
    escape = replace(s2x, "Full(inside) => { unit }", "Full(inside) => { inside }")
    yield Case("payload-out-of-arm", escape, diagnostic="SUM-PAYLOAD-SCOPE")

    reading = """struct Gauge { marker: u8, reading: u16, }
sum Keeper { Full(LifetimeDomain), }

fn pass(keeper: Keeper) -> Keeper {
    let transferred = keeper;
    return transferred;
}

fn main() -> unit {
    match try_allocate_one<Gauge>() {
        None => { unit },
        Some(grant) => {
            let OneBacking { allocation, raw } = grant;
            let slot = into_slot<Gauge>(raw);
            let original = lifetime_domain();
            let pointer = loan_read(original) { |steady|
                initialize(slot, Gauge { marker: u8(29), reading: u16(415) }, steady)
            };
            let packed = pass(Keeper::Full(original));
            let from_payload = loan_read(packed) { |whole|
                match whole {
                    Full(stability) => {
                        let target = ref_from_ptr(read, pointer, stability);
                        read(target@reading)
                    },
                }
            };
            assert(from_payload == u16(415));
            match packed {
                Full(final_owner) => {
                    let from_owner = loan_read(final_owner) { |steady|
                        let target = ref_from_ptr(read, pointer, steady);
                        read(target@reading)
                    };
                    assert(from_owner == from_payload);
                    let vacant = loan_exclusive_read(final_owner) { |ending| destroy(pointer, ending) };
                    deallocate(allocation, erase_slot<Gauge>(vacant));
                    finalize_domain(final_owner)
                },
            }
        },
    }
}
"""
    yield Case("read-real-original", reading, (4,), (1, -1))
    two_variants = (reading.replace("sum Keeper { Full", "sum Keeper { Empty, Full")
                    .replace("match whole {", "match whole {\n                    Empty => { u16(0) },")
                    .replace("match packed {", "match packed {\n                Empty => { unit },"))
    yield Case("known-full-two-variants", two_variants, (4,), (1, -1), exploratory=True)
    ref_from_payload = ("                        let target = ref_from_ptr(read, pointer, stability);\n"
                        "                        read(target@reading)")
    alias = replace(reading, ref_from_payload,
                  "                        let copy = stability;\n" +
                  ref_from_payload.replace("pointer, stability", "pointer, copy"))
    yield Case("named-ref-alias", alias, (4,), (1, -1), exploratory=True)
    derived_escape = replace(reading, ref_from_payload,
                             ref_from_payload.replace("read(target@reading)", "target"))
    yield Case("derived-ref-out-of-arm", derived_escape, diagnostic="SUM-PAYLOAD-SCOPE")
    other = replace(reading, "            let from_payload = loan_read(packed) { |whole|",
                    "            let separate = lifetime_domain();\n"
                    "            let unrelated = Keeper::Full(separate);\n"
                    "            let from_payload = loan_read(unrelated) { |whole|")
    other = replace(other, "            assert(from_payload == u16(415));",
                    "            match unrelated { Full(owner) => { finalize_domain(owner) }, };\n"
                    "            assert(from_payload == u16(415));")
    yield Case("named-borrow-wrong-domain", other, diagnostic="ALLOCATED-DOMAIN-MISMATCH")
    helper_read = """fn inspect(p: ptr<Gauge>, stability: ref<read,LifetimeDomain>) -> u16 {
    let target = ref_from_ptr(read, p, stability);
    read(target@reading)
}

"""
    passing = replace(replace(reading, "fn main()", helper_read + "fn main()"),
                      ref_from_payload, "                        inspect(pointer, stability)")
    yield Case("named-borrow-as-actual", passing, (4,), (1, -1), exploratory=True)

    vacant = """sum Keeper { Empty, Full(LifetimeDomain), }

fn main() -> unit {
    let packed = Keeper::Empty;
    let seen = loan_read(packed) { |whole|
        match whole {
            Empty => { u8(43) },
            Full(_) => { u8(7) },
        }
    };
    assert(seen == u8(43));
    match packed {
        Empty => { unit },
        Full(owner) => { finalize_domain(owner) },
    }
}
"""
    yield Case("known-empty-wildcard", vacant, exploratory=True)
    yield Case("known-empty-named-arm", replace(vacant, "Full(_)", "Full(unreached)"),
               exploratory=True)


def trace_for(case, mask):
    events = []
    for step in case.finishes:
        site = abs(step)
        failed = mask & (1 << (site - 1))
        size = case.sizes[site - 1]
        if step > 0:
            events.append(f"{'N' if failed else 'A'}{site}:{size}")
        elif not failed:
            events.append(f"F{site}:{size}")
    return " ".join(events)


def run(*args, env=None):
    return subprocess.run(args, capture_output=True, timeout=40, env=env)


def status(result, digest_stdout=False):
    if digest_stdout:
        out = {"size": len(result.stdout),
               "sha256": hashlib.sha256(result.stdout).hexdigest()}
    else:
        out = result.stdout.decode()
    return {"exit": result.returncode, "stdout": out, "stderr": result.stderr.decode()}


def probe(compiler, path, target):
    absent = target.with_name("absent-" + target.name)
    sentinel = b"/* retain existing output */\n"
    assert not absent.exists()
    target.write_bytes(sentinel)
    pre = target.stat()
    check = run(compiler, "--check", path)
    named = run(compiler, "--emit-c17-to", target, path)
    stdout = run(compiler, path)
    log = {"check": status(check), "named": status(named),
           "stdout": status(stdout, stdout.returncode == 0)}
    if named.returncode:
        new_path = run(compiler, "--emit-c17-to", absent, path)
        post = target.stat()
        log["absent"] = status(new_path)
        log["preserved"] = (target.read_bytes() == sentinel and
            (pre.st_ino, pre.st_mtime_ns) == (post.st_ino, post.st_mtime_ns) and
            not absent.exists())
        target.unlink()
        return log
    log["same_c17_bytes"] = target.read_bytes() == stdout.stdout
    log["clean"] = (log["same_c17_bytes"] and check.returncode == stdout.returncode == 0
                    and not check.stdout and not check.stderr and not stdout.stderr
                    and not named.stdout and not named.stderr)
    return log


def native(case, target):
    results = []
    for host, executable in HOSTS.items():
        for opt in ("-O0", "-O2"):
            binary = NATIVE / f"{case.name}-{host}{opt}"
            built = run(executable, "-std=c17", "-Wall", "-Wextra", "-Wpedantic", "-Werror", opt,
                        "-fno-builtin-malloc", "-fno-builtin-free",
                        target, TRACE, "-Wl,--wrap=malloc,--wrap=free", "-o", binary,
                        env=HOST_ENV if host == "clang" else None)
            result = {"host": host, "optimization": opt, "compile": status(built), "runs": []}
            results.append(result)
            if built.returncode:
                continue
            for mask in range(1 << len(case.sizes)):
                actual = run(binary, env={**os.environ, "F2467_FAIL_MASK": str(mask)})
                result["runs"].append({"mask": mask, "expected": trace_for(case, mask),
                                       **status(actual)})
    return results


def accepted(log):
    return bool(log.get("clean")) and all(
        group["compile"] == {"exit": 0, "stdout": "", "stderr": ""}
        and group["runs"] and all(
            row["exit"] == 0 and not row["stderr"] and " ".join(row["stdout"].split()) == row["expected"]
            for row in group["runs"])
        for group in log["native"])


def rejected(log, check_code, emit_code, diagnostic):
    return log.get("preserved") and log["check"]["exit"] == check_code and not log["check"]["stdout"] and all(
        log[name]["exit"] == emit_code and not log[name]["stdout"]
        and f"[{diagnostic}]" in log[name]["stderr"] for name in ("named", "absent", "stdout")
    ) and (not check_code or f"[{diagnostic}]" in log["check"]["stderr"])


def main():
    for directory in (INPUTS, GENERATED, NATIVE):
        directory.mkdir(exist_ok=True)
    logs = []
    for case in cases():
        source = INPUTS / f"{case.name}.nl"
        if case.name in ("S1x", "S2x"):
            assert source.read_text() == case.source
        else:
            source.write_text(case.source)
        output = GENERATED / f"{case.name}.c"
        log = {"case": case.name, "exploratory": case.exploratory,
               "diagnostic": case.diagnostic, **probe(CANDIDATE, source, output)}
        if output.exists():
            log["native"] = native(case, output)
        if case.name in ("S1x", "S2x"):
            baseline = probe(BASE, source, GENERATED / f"base-{case.name}.c")
            expectation = ((0, 4, "V1-BACKEND-UNSUPPORTED") if case.name == "S1x"
                           else (3, 3, "SUM-BORROWED-MATCH-PROFILE"))
            baseline["as_expected"] = bool(rejected(baseline, *expectation))
            log["baseline"] = baseline
        if case.diagnostic:
            log["as_expected"] = bool(rejected(log, 3, 3, case.diagnostic))
        elif "native" in log:
            log["as_expected"] = accepted(log)
        else:
            log["as_expected"] = None if case.exploratory else False
        logs.append(log)
        print(case.name, log["check"]["exit"], log["named"]["exit"], log["as_expected"],
              (log["check"]["stderr"] or log["named"]["stderr"]).strip(), flush=True)
    (OBS / "matrix.json").write_text(json.dumps(logs, indent=2) + "\n")
    if any(not log["as_expected"] for log in logs if not log["exploratory"]) or any(
            not log["baseline"]["as_expected"] for log in logs if "baseline" in log):
        raise SystemExit("Review an unresolved required comparison")


if __name__ == "__main__":
    main()
