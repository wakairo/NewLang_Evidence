"""Fixed-main C/Pank pilot and paired safe negative controls."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import time

HERE = Path(__file__).resolve().parent
MAIN = "c7881021ab61c7154c15f9a3f8b850da4ad28a8e"
OBSERVED_BINARY = "ab32d594624df938718b47aa0c70e0b37a13c70dbfb52cb3ecaad369a725879e"
GCC = ["gcc-14", "-std=c17", "-Wall", "-Wextra", "-pedantic", "-I", HERE]
SAN = ["-O1", "-fsanitize=address,undefined,bounds", "-fno-sanitize-recover=all", "-no-pie"]
WRAP = ["-Wl,--wrap=calloc", "-Wl,--wrap=free", "-fno-builtin-calloc", "-fno-builtin-free"]
NEGATIVES = {
    "c": {
        "omit-release": ("    free(old);", "    (void)old;"),
        "repeat-release": ("    free(old);", "    free(old);\n    free(old);"),
        "stale-length": ("    sink->used = n + 1;", "    sink->used = n;"),
    },
    "pank": {
        "omit-release": ("                release_heap(old);", "                unit;"),
        "repeat-release": ("                release_heap(old);", "                release_heap(old);\n                release_heap(old);"),
        "stale-length": ("                store(sink@used, n + usize(1));", "                store(sink@used, n);"),
    },
}


def swap(source, old, new):
    assert source.count(old) == 1
    return source.replace(old, new)


def invoke(command):
    started = time.monotonic_ns()
    with_env = dict(os.environ, ASAN_OPTIONS="detect_leaks=1:halt_on_error=1", UBSAN_OPTIONS="halt_on_error=1")
    r = subprocess.run(command, capture_output=True, text=True, env=with_env, timeout=90)
    return r, round((time.monotonic_ns() - started) / 1e6, 3)


def checked(command):
    r, elapsed = invoke(command)
    if r.returncode or r.stderr:
        raise RuntimeError(f"{command[0]} returned {r.returncode}\n{r.stderr}")
    return r.stdout, elapsed


def measure(compiler, out, arm, source, tag):
    folder = out / f"{arm}-{tag}"
    folder.mkdir()
    ext = "c" if arm == "c" else "nl"
    entry = folder / f"source.{ext}"
    entry.write_text(source)
    row = {"original_source_lines": sum(bool(s.strip()) for s in source.splitlines())}
    unit = entry
    includes = ["-include", HERE / "api.h"]
    if arm == "c":
        test, elapsed = invoke([*GCC, "-O0", "-fanalyzer", *includes, "-c", entry, "-o", folder / "analyzed.o"])
        row["c_analyzer_ms"] = elapsed
        row["c_analyzer_findings"] = re.findall(r"\[-W(analyzer-[\w-]+|use-after-free|unused-variable)\]",test.stderr)
        if test.returncode:
            raise RuntimeError(test.stderr)
    else:
        check, row["pank_check_ms"] = invoke([compiler, "--check", entry])
        result, row["pank_emit_ms"] = invoke([compiler, "--contracts=check", "--emit-c-library", folder / "port", entry])
        row["check_code"] = check.returncode
        row["emit_code"] = result.returncode
        row["pank_diagnostics"] = sorted(set(re.findall(r"\[([\w-]+)\]", check.stderr+result.stderr)))
        if check.returncode or result.returncode:
            assert tag in ("omit-release", "repeat-release") and check.returncode==3 and result.returncode==3
            return row
        unit = folder / "port.c"
        includes += ["-include", folder / "port.h"]
        row["pank_generated_assert_paths"] = unit.read_text().count("NewLang: assertion failed")
    binary = folder / "oracle"
    flags = ["-Werror"] if tag in ("before", "after") else ["-Wno-use-after-free"]
    _, row["gcc_asan_ubsan_build_ms"] = checked([*GCC, *flags, *SAN, *WRAP, *includes, unit, HERE / "oracle.c", "-o", binary])
    result, row["oracle_ms"] = checked([binary, "before" if tag == "before" else "after", tag])
    row["oracle"] = json.loads(result)
    assert row["oracle"]["cases"]==480
    if tag in ("before", "after"):
        assert row["oracle"]["accepted"]==480
    else:
        key = {"omit-release": "leak", "repeat-release": "duplicate", "stale-length": "result"}[tag]
        assert row["oracle"][key]>0, row
    return row


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("compiler", type=lambda p: Path(p).resolve())
    p.add_argument("out", type=lambda p: Path(p).resolve())
    args = p.parse_args()
    build = hashlib.sha256(args.compiler.read_bytes()).hexdigest()
    args.out.mkdir()
    result = {"compiler_observed_main": MAIN, "newlangc_sha256": build, "reference_cli_match": build==OBSERVED_BINARY, "arms": {}}
    for arm, ext in (("c","c"),("pank","nl")):
        old = (HERE / f"base.{ext}").read_text()
        changed = swap(old, "if (ok || false)", "if (ok || true)")
        rows = {}
        for tag, value in (("before",old),("after",changed)):
            rows[tag] = measure(args.compiler,args.out,arm,value,tag)
        for tag, (a,b) in NEGATIVES[arm].items():
            rows[tag] = measure(args.compiler,args.out,arm,swap(changed,a,b),tag)
        result["arms"][arm] = rows
    (args.out / "observations.json").write_text(json.dumps(result,indent=2)+"\n")
    print("Verified both positive versions and three matched controls per language.")


if __name__ == "__main__":
    main()
