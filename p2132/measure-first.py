"""Measure the independently frozen ordinary CLI and strict native controls."""
from pathlib import Path
import re
import runpy
import shlex
import subprocess
import sys


def main(compiler, observer, evidence, clang, scratch, pin):
    root = Path(__file__).resolve().parent
    evidence, scratch = Path(evidence), Path(scratch)
    first = pin == "gate0"
    targets = {
        "explicit-some": (0, b"actual operand\nSome 73\nwrite 0 64 73\ndisplay 73\npost 73 101\n"),
        "explicit-none": (1, b"actual operand\nNone\ndisplay 31\npost 64 101\n"),
        "implicit-some": (0, b"actual operand\nSome 73\nwrite 0 64 73\ndisplay 73\npost 73 101\n"),
        "implicit-none": (1, b"actual operand\nNone\ndisplay 31\npost 64 101\n"),
        "implicit-bounds": "ARRAY4-INDEX-BOUNDS",
        "implicit-escaped-writer": "ARRAY4-FORM-UNSUPPORTED",
        "nonunit-tail": "ARRAY4-FORM-UNSUPPORTED",
        "abrupt-return": "ARRAY4-FORM-UNSUPPORTED",
    }
    if first:
        for name in ("implicit-some", "implicit-none", "implicit-bounds"):
            targets[name] = "ARRAY4-FORM-UNSUPPORTED"

    observe = runpy.run_path(observer)["observed"]
    emitted = {}

    def run(label, args):
        prefix = evidence / label
        result = subprocess.run(args, capture_output=True, timeout=45)
        Path(f"{prefix}.command").write_text(shlex.join(args) + "\n")
        Path(f"{prefix}.status").write_text(f"{result.returncode}\n")
        Path(f"{prefix}.stdout").write_bytes(result.stdout)
        Path(f"{prefix}.stderr").write_bytes(result.stderr)
        return result

    def make_and_run(label, text, expected):
        source, native = evidence / f"{label}.c", str(scratch / "native")
        source.write_bytes(text)
        for host in ("/usr/bin/gcc", clang):
            for level in (0, 2):
                tag = f"{label}.{Path(host).name}.O{level}"
                result = run(tag + ".compile", [host, f"-O{level}", "-std=c17", "-Wall",
                             "-Wextra", "-Werror", "-pedantic-errors", str(source), "-o", native])
                assert result.returncode == 0 and not result.stderr, result
                process = run(tag + ".native", [native])
                assert process.returncode == 0 and not process.stderr and process.stdout == expected, process

    for name, target in targets.items():
        src = str(root / "controls" / (name + ".nl"))
        checked = run(name + ".check", [compiler, "--check", src])
        generated = run(name + ".c17", [compiler, src])
        if isinstance(target, str):
            output, missing = scratch / "previous.c", scratch / "absent.c"
            output.write_bytes(b"existing complete C\n")
            previous = output.stat()
            named = run(name + ".named", [compiler, "--emit-c17-to", str(output), src])
            absent = run(name + ".absent", [compiler, "--emit-c17-to", str(missing), src])
            for result in (checked, generated, named, absent):
                assert result.returncode == 3 and not result.stdout and target.encode() in result.stderr, result
            assert output.read_bytes() == b"existing complete C\n" and not missing.exists()
            current = output.stat()
            fields = ("st_ino", "st_mtime_ns", "st_ctime_ns")
            assert tuple(getattr(current, f) for f in fields) == tuple(getattr(previous, f) for f in fields)
            print(name, target, "stdout empty; both output paths preserved")
            continue
        assert checked.returncode == 0 and not (checked.stdout or checked.stderr), checked
        assert generated.returncode == 0 and generated.stdout and not generated.stderr, generated
        emitted[name] = generated.stdout
        index, trace = target
        make_and_run(name + ".actual", generated.stdout, b"")
        make_and_run(name + ".observer", observe(generated.stdout, index, 0), trace)
        print(name, "CHECK/C17 and strict GCC/Clang O0/O2", trace.decode().splitlines())

    for branch in ("some", "none"):
        explicit = "explicit-" + branch
        if not first:
            baseline = root / "raw" / "gate0" / (explicit + ".c17.stdout")
            assert emitted[explicit] == emitted["implicit-" + branch] == baseline.read_bytes()
            print(branch, "generated C byte-identical across both completion forms and Gate 0")


if __name__ == "__main__":
    main(*sys.argv[1:])
