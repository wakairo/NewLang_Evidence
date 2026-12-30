"""Measure the published fixed source and its one-line change in both languages."""
import argparse
import hashlib
import json
import pathlib
import re
import subprocess
import time

HERE = pathlib.Path(__file__).resolve().parent
SOURCES = {"c": "fixed.c", "pank": "fixed.nl"}


def call(args):
    started = time.monotonic_ns()
    result = subprocess.run(args, check=False, text=True, capture_output=True, timeout=60)
    return result, round((time.monotonic_ns() - started) / 1_000_000, 3)


def check(args):
    result, elapsed = call(args)
    if result.returncode:
        raise RuntimeError(f"{args[0]} returned {result.returncode}\n{result.stderr}")
    return result.stdout.strip(), elapsed


def change(arm, body, value):
    before = "selector < 3" if arm == "c" else "index < usize(3)"
    after = f"selector < {value}" if arm == "c" else f"index < usize({value})"
    assert body.count(before) == 1 and len(body.splitlines()) == len(body.replace(before, after).splitlines())
    return body.replace(before, after)


def find_bad_index(arm, body):
    """Recognize only the shape of the published fixture and its one-line variants."""
    patterns = {
        "c": (r"values\[(\d+)\] = \{seed, 11, 29, 47\};\s*"
              r"if \(selector < (\d+)\) \{\s*return values\[selector\];\s*\}\s*return 256;"),
        "pank": (r"let values = Array<u8,(\d+)>\{seed, u8\(11\), u8\(29\), u8\(47\)\};\s*"
                 r"let index = usize\(selector\);\s*if \(index < usize\((\d+)\)\) \{\s*"
                 r"loan_read\(values\) \{ \|view\|\s*let window = array_span\(view\);\s*"
                 r"u32\(read\(element\(window, index\)\)\)\s*\}\s*\} else \{\s*u32\(256\)\s*\}"),
    }
    matched = re.search(patterns[arm], body)
    if not matched:
        raise ValueError("This bounds witness covers only the published lookup shape")
    size, limit = map(int, matched.groups())
    return next((i for i in range(256) if i < limit and i >= size), None)


def measure(arm, compiler, build, body, limit):
    out = build / f"{arm}-{limit}"
    out.mkdir()
    source = out / SOURCES[arm]
    source.write_text(body)
    unit = source
    command = ["gcc-14", "-std=c17", "-Wall", "-Wextra", "-Werror", "-pedantic", "-O2",
               "-fsanitize=undefined,bounds", "-fno-sanitize-recover=all"]
    result = {}
    if arm == "pank":
        prefix = out / "port"
        _, result["emit_c17_ms"] = check([compiler, "--contracts=check", "--emit-c-library", prefix, source])
        unit = prefix.with_suffix(".c")
        command += ["-include", prefix.with_suffix(".h")]
    else:
        _, result["static_analyzer_ms"] = check([*command, "-fanalyzer", "-c", source, "-o", out / "analyzed.o"])
    binary = out / "check"
    _, result["gcc_link_ms"] = check([*command, unit, HERE / "oracle.c", "-o", binary])
    stdout, result["full_domain_ms"] = check([binary, str(limit)])
    assert stdout == "65536"
    result["full_domain_checked"] = int(stdout)
    result["runtime_assert_sites"] = unit.read_text().count("NewLang: assertion failed") if arm == "pank" else len(re.findall(r"\bassert\s*\(", body))
    result["source_lines"] = sum(bool(line.strip()) for line in body.splitlines())
    result["source_bytes"] = len(body.encode())
    result["bad_index"] = find_bad_index(arm, body)
    assert result["bad_index"] is None
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("compiler", type=pathlib.Path)
    p.add_argument("output", type=pathlib.Path, help="new path for output")
    a = p.parse_args()
    a.output.mkdir()
    identity = hashlib.sha256(a.compiler.read_bytes()).hexdigest()
    result = {"compiler_sha256": identity, "arms": {}}
    for arm, path in SOURCES.items():
        original = (HERE / path).read_text()
        changed = change(arm, original, 4)
        broken = change(arm, original, 5)
        results = {}
        results["before"] = measure(arm, a.compiler.resolve(), a.output, original, 3)
        results["after"] = measure(arm, a.compiler.resolve(), a.output, changed, 4)
        results["changed_source_lines"] = sum(x != y for x, y in zip(original.splitlines(), changed.splitlines()))
        results["negative_bound_witness"] = find_bad_index(arm, broken)
        assert results["changed_source_lines"] == 1 and results["negative_bound_witness"] == 4
        if arm == "pank":
            bad = a.output / "bad.nl"
            bad.write_text(broken)
            rejected, _ = call([a.compiler.resolve(), "--emit-c-library", a.output / "negative", bad])
            assert rejected.returncode != 0 and "SPAN-ELEMENT-BOUNDS" in rejected.stderr, rejected.stderr
            results["negative_pank_diagnostic"] = "SPAN-ELEMENT-BOUNDS"
        result["arms"][arm] = results
    (a.output / "result.json").write_text(json.dumps(result, indent=2)+"\n")
    print("C and Pank: 65,536 inputs before and after; negative bounds witness = 4")


if __name__ == "__main__":
    main()
