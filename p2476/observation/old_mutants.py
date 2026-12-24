"""Run the broken programs of the former tests, unchanged, under the new observation (#2476).

usage: old_mutants.py CHECKOUT BUILD CC   (BUILD has the ordinary newlangc and the probes)
The former tests are read from the commit before the change. Only their build-and-run step is replaced."""
import pathlib, re, subprocess, sys, tempfile
repo, build, cc = pathlib.Path(sys.argv[1]), sys.argv[2], sys.argv[3]
BASE = "3d7d898"
sys.path.insert(0, str(repo / "tests/p2476"))
import heap_trace as H
from five_roots import LINKS, ORDER
sys.path.insert(0, str(repo / "tests/integration"))
FIX = repo / "tests/fixtures"
TESTS = {  # file, probe, fixture, values, steps, order, links
    "two_heap": ("two_heap_checked_probe", "two_heap_semantic.nl", [1, 2], "1.0=2 r1.0 1.0=-", (2, 1), 1),
    "allocated": ("allocated_checked_probe", "allocated_node_semantic.nl", [2], "", (1,), 1),
    "handoff": ("handoff_checked_probe", "live_tail_handoff.nl", [1, 2], "1.0=2 r1.0 1.0=-", (2, 1), 1),
    "five": ("five_checked_probe", "five_root_three_field.nl", [1, 2, 3, 4, 5], LINKS, ORDER, 3),
}
HEAD = """#include <stddef.h>
#include <stdint.h>
uintptr_t trace_block(size_t);
#define test_allocated_address(i) ((void *)trace_block((i) + 1))
"""
def machine(root, code):
    (root / "m.c").write_text(code)
    subprocess.run([cc, "-std=c17", "-w", "-O2", "-c", root / "m.c", "-o", root / "m.o"], check=True)
    subprocess.run(["objcopy", "-O", "binary", "--only-section=.text*", root / "m.o", root / "m.bin"], check=True)
    return (root / "m.bin").read_bytes()
total = noticed = 0
for test, (probe, fixture, values, steps, order, links) in TESTS.items():
    text = subprocess.run(["git", "-C", repo, "show", f"{BASE}:tests/integration/{test}_native_test.py"],
                          capture_output=True, text=True, check=True).stdout
    caught, runs = [], []
    def native(root, name, code, *args, **k):
        runs.append(name)
        if k.get("broken") or k.get("mutant") or k.get("corrupt"):
            caught.append((name, code, k.get("fail")))
    # The definition stays in the file; the calls go to the recorder.
    text = re.sub(r"(?<!def )\bnative\(", "RECORD(", text)
    sys.argv = [test, f"{build}/newlangc", f"{build}/{probe}", cc, str(FIX / fixture), "none"]
    out = sys.stdout; sys.stdout = open("/dev/null", "w")
    try:
        exec(compile(text, test, "exec"), {"__file__": str(repo / f"tests/integration/{test}_native_test.py"),
                                           "__name__": "__main__", "RECORD": native})
    finally:
        sys.stdout = out
    with tempfile.TemporaryDirectory() as d:
        root = pathlib.Path(d)
        # Control: the same emitted C, not broken, gives exactly the expected trace in every world.
        plain = H.run([f"{build}/newlangc", FIX / fixture]).stdout
        exe = H.tracer(cc, root, HEAD + plain, links, "plain", strict=False)
        for fail in range(len(values) + 1):
            got = H.run([exe], TRACE_FAIL=str(fail))
            assert (got.returncode, got.stdout) == (0, H.expected(values, steps, order, links, fail or None)), (test, fail)
        print(f"{test}\tunbroken\tsame trace\t(control)")
        for name, code, fail in caught:
            exe = H.tracer(cc, root, HEAD + code, links, "m-" + re.sub(r"\W", "", name), strict=False)
            got = H.run([exe], TRACE_FAIL=str(fail or 0))
            want = H.expected(values, steps, order, links, int(fail) if fail else None)
            diff = got.stdout != want or got.returncode != 0
            total += 1; noticed += diff
            a, b = got.stdout.split("\n"), want.split("\n")
            same = machine(root, HEAD + code) == machine(root, HEAD + plain)
            i = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
            print(f"{test}\t{name}\t{'NOTICED' if diff else 'same trace'}\t" +
                  (f"got {' '.join(a[i:i+3])!r}, want {' '.join(b[i:i+3])!r}" if diff else
                   "same machine code as the unbroken program" if same else "differs only in values that no node shows"))
import local_trace as L  # noqa: E402
text = H.run([f"{build}/newlangc", FIX / "node_initial_some.nl"]).stdout
want = ["node0: 0=-,29", "0: 0=-,29", "node1: 0=-,29 1=0,61", "0: 0=-,29 1=0,61", "end: 0=-,29 1=0,61"]
L.run_c17(cc, "none", L.traced(text), lambda out: out.splitlines() == want)
some = r"\{ 1, (nl_v_\d+) \}"
broken = {"tag": re.sub(some, r"{ 0, \1 }", text, count=1),
          "pointer": re.sub(some, r"{ 1, NULL };\n(void)\1", text, count=1)}
broken.update({"sibling" + k: text.replace("NL_NODE_FINISH();", f"nl_b_0_{k}.f1 ^= 1;\nNL_NODE_FINISH();") for k in "14"})
for name, code in broken.items():
    assert code != text
    outs = []
    L.run_c17(cc, "none", L.traced(code), lambda out: outs.append(out.splitlines()) or True)
    diff = all(out != want for out in outs)
    total += 1; noticed += diff
    print(f"node_initial\t{name}\t{'NOTICED' if diff else 'same trace'}\tgot {outs[0][-1]!r}, want {want[-1]!r}")
print("total", total, "noticed", noticed)
