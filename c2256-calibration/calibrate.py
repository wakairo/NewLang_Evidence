import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

root = Path(sys.argv[1])
spec = Path(sys.argv[2]).read_text()
work = root / "freeze-calibration"
work.mkdir(exist_ok=True)
compiler = root / "build/newlangc"
examples = re.findall(r"```newlang\n(.*?)\n```", spec, re.S)
paths = {
    "family-call": "tests/p2155/source/applied-call.nl",
    "family-distinct": "tests/p2155/source/byte-call.nl",
    "loop-single": "tests/p1184/sources/01-helper-loop.nl",
    "simple-entry": "tests/p965/sources/plain.nl",
    "call-state": "tests/p2175/all-return-disjoint-roots.nl",
    "div-serial": "tests/p2234/serial_rate_guard.pank",
    "bounded-conversion": "tests/p1890/source/roundtrip-in-range.nl",
    "wrong-conversion": "tests/p1890/source/unguarded.nl",
    "array-old-repr": "tests/p791/sources/copy_array.nl",
    "field-link-ended": "tests/p761/controls/negative_ended_root.nl",
}
def write(name, text):
    path = work / (name + ".pank")
    path.write_text(text.strip() + "\n")
    paths[name] = path
def get(marker):
    return next(x for x in examples if marker in x)
write("spec-counter", get("struct Counter { amount: u8 }"))
write("spec-sum-count", get("sum Reading { Empty, Ready(Sample), Cached(Sample), }") + "\nfn main() -> unit { let result = process(sample(u8(2))); unit }")
write("spec-sum-ticket", get("sum Ticket { Vacant, Held(LifetimeDomain), }").replace("fn example()", "fn main()"))
def main(body):
    return "fn main() -> unit {\n" + body + "\nunit\n}\n"
def raw(body):
    return main("""match try_allocate_one<u8>() {
    None => { unit },
    Some(grant) => {
        let OneBacking { allocation, raw } = grant;
        loan_read(raw) { |s| """ + body + """ };
        deallocate(allocation, raw)
    },
};""")
write("spec-raw-scalar", raw("let n = storage_len(s); storage_write_byte(s, usize(0), byte(u8(7))); let observed = storage_read_byte(s, usize(0)); unit"))
write("spec-raw-copy", raw("storage_write_byte(s, usize(0), byte(u8(7))); copy_raw_bytes(s, usize(0), s, usize(0), usize(1)); let observed = storage_read_byte(s, usize(0)); unit"))
write("spec-raw-undefined", raw("let observed = storage_read_byte(s, usize(0)); unit"))
array = "let a = Array<Option<u8>,4>{Option<u8>::Some(u8(1)), Option<u8>::None, Option<u8>::Some(u8(5)), Option<u8>::None};"
write("spec-span", main(array + " loan_read(a) { |r| let s = array_span(r); let v = read(element(s, usize(2))); unit };"))
write("spec-span-bound", main(array + " loan_read(a) { |r| let s = array_span(r); let v = read(element(s, usize(4))); unit };"))
write("spec-consumer", main(array + " consume_array(a, { |element_value: Option<u8>| unit });"))
write("spec-guard-copy", """fn share(x: usize, y: usize) -> usize {
    let d = y;
    if (y == usize(0)) { return usize(0); } else { unit };
    x / d
}
fn main() -> unit { let result = share(usize(20), usize(5)); unit }""")
write("spec-domain-only", main("let life = lifetime_domain(); finalize_domain(life);"))
write("spec-assert", main("let n = usize(3); assert(n > usize(0));"))
def run(cmd, name, stage):
    result = subprocess.run(list(map(str, cmd)), capture_output=True, timeout=20)
    prefix = work / f"{name}.{stage}"
    prefix.with_suffix(prefix.suffix + ".stdout").write_bytes(result.stdout)
    prefix.with_suffix(prefix.suffix + ".stderr").write_bytes(result.stderr)
    return {
        "exit": result.returncode,
        "first": next((line for line in result.stderr.decode(errors="replace").splitlines() if line.strip()), ""),
        "stdout_bytes": len(result.stdout),
        "stdout_sha256": hashlib.sha256(result.stdout).hexdigest(),
        "stderr_sha256": hashlib.sha256(result.stderr).hexdigest(),
    }
records = {}
for name, path in paths.items():
    path = root / Path(path)
    if not path.is_file():
        records[name] = {"source": str(path.relative_to(root)), "status": "NOT_RUN missing fixture"}
        continue
    content = path.read_bytes()
    relative = str(path.relative_to(root))
    rec = records[name] = {
        "source": relative, "bytes": len(content), "sha256": hashlib.sha256(content).hexdigest(),
        "check": run([compiler, "--check", relative], name, "check"),
        "emit": run([compiler, relative], name, "emit"),
    }
    if rec["emit"]["exit"] == 0 and rec["emit"]["stdout_bytes"]:
        rec["cc_object"] = run(["gcc", "-x", "c", "-std=c17", "-pedantic-errors", "-Wall", "-Wextra", "-Werror", "-c", work / f"{name}.emit.stdout", "-o", work / f"{name}.o"], name, "cc")
(work / "observations.json").write_text(json.dumps(records, ensure_ascii=False, indent=2) + "\n")
for name, rec in records.items():
    if "check" not in rec:
        print(name, rec["status"])
        continue
    print(name, rec["check"]["exit"], rec["check"]["first"], rec["emit"]["exit"], rec["emit"]["first"], rec.get("cc_object", {}).get("exit", "—"))
