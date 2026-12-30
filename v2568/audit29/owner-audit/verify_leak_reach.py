"""Compare ownership diagnostics when the C caller is in a separate file."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent / "leak-reach"
GCC = ["gcc-14", "-std=c17", "-pedantic-errors", "-Wall", "-Wextra"]


def run(command, label, output, env=None):
    result = subprocess.run(command, text=True, capture_output=True, env=env, timeout=45)
    log = result.stdout + result.stderr
    (output / f"{label}.log").write_text(log)
    return result.returncode, log


def checked(command, label, output, env=None):
    code, log = run(command, label, output, env)
    if code:
        raise RuntimeError(f"{label} unexpectedly exited {code}: {log}")
    return log


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("compiler", type=lambda s: Path(s).resolve())
    parser.add_argument("output", type=lambda s: Path(s).resolve())
    args = parser.parse_args()
    output = args.output
    output.mkdir()
    leaking = (HERE / "l2lib.c").read_text()
    same_unit = (HERE / "l2fix.c").read_text()
    if not same_unit.startswith(leaking):
        raise ValueError("The fixed C caller and library do not match")
    driver = "#include <stdlib.h>\nstruct I{unsigned char*p,*r;};\nint f(struct I*);\n"
    repaired = leaking.replace("free(o.r);return 1;", "free(o.r);free(o.p);return 1;")
    if leaking.count("free(o.r);return 1;") != 1:
        raise ValueError("Expected one omitted release in the C control")
    caller = output / "caller.c"
    caller.write_text(driver + same_unit.removeprefix(leaking))
    caller_diagnostics = checked([*GCC, "-fanalyzer", "-c", caller, "-o", output / "caller.o"], "caller-analyzer", output)
    if "warning:" in caller_diagnostics:
        raise RuntimeError("The standalone C caller acquired a new analyzer warning")

    rows = {"standalone_caller_analyzer_warnings": 0}
    for kind, library in (("leaking", leaking), ("repaired", repaired)):
        for layout in ("same-unit", "separate-units"):
            label = f"{kind}-{layout}"
            unit = output / f"{label}.c"
            unit.write_text(library + (same_unit.removeprefix(leaking) if layout == "same-unit" else ""))
            compiled = output / f"{label}.o"
            diagnostic = checked([*GCC, "-fanalyzer", "-c", unit, "-o", compiled], label + "-analyzer", output)
            warnings = re.findall(r"(?m)^.*warning:.*$", diagnostic)
            analyzer_categories = re.findall(r"\[-W([^]]+)\]", "\n".join(warnings))
            analyzer_expected = ["analyzer-malloc-leak"] if label == "leaking-same-unit" else []
            if analyzer_categories != analyzer_expected or len(warnings) != len(analyzer_expected):
                raise RuntimeError(f"{label}: analyzer warning mismatch {warnings}")
            native = output / label
            source = [unit, caller] if layout == "separate-units" else [unit]
            checked([*GCC, "-Werror", "-g", "-fsanitize=address,undefined", "-fno-pie", "-no-pie",
                     *source, "-o", native], label + "-build", output)
            env = dict(os.environ, ASAN_OPTIONS="detect_leaks=1:halt_on_error=1", UBSAN_OPTIONS="halt_on_error=1")
            native_exit, native_log = run([native], label + "-native", output, env)
            leak_report = "32 byte(s) leaked in 1 allocation(s)" in native_log
            if (native_exit, leak_report) != ((1, True) if kind == "leaking" else (0, False)):
                raise RuntimeError(f"{label}: unexpected native leak result {native_exit}")
            rows[label] = {"gcc_analyzer": analyzer_categories, "native_sanitizer_exit": native_exit,
                           "native_leaked_bytes": 32 if leak_report else 0}

    for kind, source in (("leaking", "l2bad.nl"), ("repaired", "l2ok.nl")):
        code, log = run([args.compiler, "--check", HERE / source], "pank-" + kind, output)
        codes = sorted(set(re.findall(r"\[([A-Z][A-Z0-9-]+)\]", log)))
        if (code, codes) != ((3, ["P5-SCOPE-OBLIGATION"]) if kind == "leaking" else (0, [])):
            raise RuntimeError(f"{source}: unexpected CHECK result {code}, {codes}")
        rows[f"Pank-{kind}"] = {"check_exit": code, "diagnostics": codes}
    print(json.dumps(rows, indent=2))


if __name__ == "__main__":
    main()
