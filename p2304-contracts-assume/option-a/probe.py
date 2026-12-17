from pathlib import Path
import re
import subprocess

root = Path(__file__).resolve().parent
compiler = Path("/workspace/scratch/p2304/build/newlangc")
repo = Path("/workspace/scratch/p2304/source")
cases = {
    "predicate-arithmetic": ("""
fn divide(amount: usize, divisor: usize) -> usize {
    assert(divisor != usize(0) && { usize(100) / divisor } > usize(0));
    amount / divisor
}
fn main() -> unit {
    let observed = divide(usize(81), usize(7));
    observed;
    unit
}
""", 11),
    "ordered-unit-actual": ("""
fn mark(value: usize) -> usize { value }
fn finish(first: usize, evidence: unit, last: usize) -> usize {
    assert(first != usize(0));
    last / first
}
fn main() -> unit {
    let seed = mark(usize(6));
    let ready = seed == usize(6);
    let observed = finish(mark(usize(3)), assert(ready), mark(usize(24)));
    observed;
    unit
}
""", 8),
    "retained-write": ("""
struct Pair { left: usize, right: usize }
fn read_after(product: Pair, replacement: usize) -> usize {
    loan_write(product@left) {
        |target|
        assert(replacement > usize(0));
        replace(target, replacement);
        unit
    };
    assert(product@left != usize(0));
    product@right / product@left
}
fn main() -> unit {
    let input = Pair { left: usize(1), right: usize(16) };
    let observed = read_after(input, usize(2));
    observed;
    unit
}
""", 8),
    "ordinary-declared-assert": ("""
fn assert(value: usize) -> usize { value }
fn main() -> unit {
    let observed = assert(usize(5));
    observed;
    unit
}
""", 5),
}

def run(args, check=False):
    return subprocess.run(args, capture_output=True, check=check, timeout=10)

def mark_observed(code, value):
    mains = list(re.finditer(r"^static void nl_(?:qty_)?fn_\d+\(void\)\n\{\n(?P<body>[\s\S]*?)^\}", code, re.M))
    assert len(mains) == 1, len(mains)
    main = mains[0]
    vars = list(re.finditer(r"^    (?:const )?size_t (nl_local_\d+) = [^;\n]+;\n", main["body"], re.M))
    assert vars, main["body"]
    var = vars[-1]
    point = main.start("body") + var.end()
    return "#include <stdlib.h>\n" + code[:point] + f"    if ({var[1]} != {value}) abort();\n" + code[point:]

def probe(name, source, expected):
    file = root / (name + ".pank")
    file.write_text(source.strip() + "\n")
    checked = run([compiler, "--contracts=assume", "--check", file])
    plain = run([compiler, file])
    assume = run([compiler, file, "--contracts=assume"])
    print(name, f"CHECK={checked.returncode} check-C17={plain.returncode} assume-C17={assume.returncode}", flush=True)
    if checked.returncode or plain.returncode or assume.returncode:
        print((checked.stderr or plain.stderr or assume.stderr).decode().strip())
        return
    explicit = run([compiler, "--contracts=check", file], check=True)
    assert plain.stdout == explicit.stdout
    for tag, generated in [("check", plain.stdout), ("assume", assume.stdout)]:
        named = root / f"{name}-{tag}.c"
        assert not run([compiler, "--emit-c17-to", named, f"--contracts={tag}", file], check=True).stdout
        assert named.read_bytes() == generated
        if name == "ordinary-declared-assert":
            assert plain.stdout == assume.stdout
        else:
            assert (b"NewLang: assertion failed" in generated) == (tag == "check")
        if name == "predicate-arithmetic":
            # The assertion-only division must disappear along with its branch,
            # while the actual result division stays in the generated C.
            assert generated.count(b" / ") == (2 if tag == "check" else 1)
        c = root / f"{name}-{tag}-observed.c"
        c.write_text(mark_observed(generated.decode(), expected))
        out = root / f"{name}-{tag}"
        built = run(["cc", "-std=c17", "-Wall", "-Wextra", "-Werror",
                     "-pedantic-errors", "-O2", c, "-o", out])
        if built.returncode:
            print(tag, "C compile", built.stderr.decode())
        assert built.returncode == 0
        native = run([out], check=True)
        assert native.stdout == native.stderr == b""
        print(f"  {tag}: named=stdout, strict C17, result={expected}")
    if name == "ordered-unit-actual":
        # Extract every remaining call to mark() in main's generated body.
        for tag in ("check", "assume"):
            code = (root / f"{name}-{tag}.c").read_text()
            marker = re.search(r"^static size_t (nl_fn_\d+)\((?:const )?size_t nl_local_\d+\);", code, re.M)
            assert marker, code
            call_pattern = r"^    const size_t (?P<arg>nl_actual_\d+_0) = \(\(size_t\)UINTMAX_C\((?P<input>\d+)\)\);\n"
            call_pattern += r"    const size_t nl_call_\d+ = " + marker[1] + r"\((?P=arg)\);"
            calls = re.findall(call_pattern, code, re.M)
            assert [int(value) for _, value in calls] == [6, 3, 24], code
        print("  mark arguments retained in order 6, 3, 24 in both modes")

print(run(["git", "-C", repo, "rev-parse", "HEAD", "HEAD^{tree}"], check=True).stdout.decode().strip())
for name, (source, expected) in cases.items():
    probe(name, source, expected)

source = root / "predicate-arithmetic.pank"
output = root / "protected-output.c"
output.write_text("preserve\n")
before = output.stat()
reject = run([compiler, "--contracts=assume", "--emit-c17-to", output, "--contracts=check", source])
after = output.stat()
assert reject.returncode == 2 and reject.stdout == b"" and b"P0-CLI-CONTRACTS" in reject.stderr
assert output.read_text() == "preserve\n" and before.st_ino == after.st_ino
assert before.st_mtime_ns == after.st_mtime_ns and not list(root.glob("*.tmp.*"))
print("conflicting option rejected before named staging, inode and bytes preserved")

for mode in ("check", "assume"):
    bad = root / "predicate-wrong-value.pank"
    bad.write_text(cases["predicate-arithmetic"][0].replace("assert(divisor != usize(0) && { usize(100) / divisor } > usize(0));", "assert(amount != usize(0));").strip() + "\n")
    rejected = run([compiler, f"--contracts={mode}", "--check", bad])
    assert rejected.returncode == 3 and b"USIZE-DIVISION-NONZERO" in rejected.stderr
print("wrong divisor proof rejected identically at CHECK in both modes")
