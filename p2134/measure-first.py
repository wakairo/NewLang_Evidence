"""Run the frozen controls through ordinary CHECK/C17 and strict native."""
from pathlib import Path
import runpy
import shlex
import subprocess
import sys


def main(compiler, suite, evidence, clang, temp, mode):
    root = Path(__file__).resolve().parent
    evidence, temp = Path(evidence), Path(temp)
    some = b"actual operand\nSome 53\nwrite 1 144 53\ndisplay 53\npost 37 53\n"
    none = b"actual operand\nNone\ndisplay 19\npost 37 144\n"
    outside = "ARRAY4-FORM-UNSUPPORTED"
    cases = {
        "named-some": (2, False, (), some),
        "named-none": (3, False, (), none),
        "mixed-first-direct": (2, False, (1,), some),
        "mixed-second-direct": (2, False, (0,), some),
        "both-direct-some": (2, False, (1, 0), some),
        "both-direct-none-dst-first": (3, True, (1, 0), none),
        "direct-duplicate-field": outside,
        "direct-wrong-root": outside,
        "direct-index-bounds": "ARRAY4-INDEX-BOUNDS",
        "mixed-missing-discard": outside,
        "mixed-wrong-discard": outside,
        "nominal-fanout-control": (None, False, (), b""),
    }
    if mode == "gate0":
        for name in ("mixed-first-direct", "mixed-second-direct", "both-direct-some",
                     "both-direct-none-dst-first", "direct-index-bounds"):
            cases[name] = outside
    observe = runpy.run_path(suite)["observed"]

    def invoke(label, args):
        path = evidence / label
        result = subprocess.run(args, capture_output=True, timeout=45)
        for suffix, value in (("stdout", result.stdout), ("stderr", result.stderr),
                              ("status", f"{result.returncode}\n".encode()),
                              ("command", (shlex.join(args) + "\n").encode())):
            Path(f"{path}.{suffix}").write_bytes(value)
        return result

    def native(label, text, expected):
        source, program = evidence / f"{label}.c", str(temp / "control-bin")
        source.write_bytes(text)
        for host in ("/usr/bin/gcc", clang):
            for opt in (0, 2):
                label_opt = f"{label}.{Path(host).name}.O{opt}"
                command = [host, "-std=c17", "-Wall", "-Wextra", "-Werror",
                           "-pedantic-errors", f"-O{opt}", str(source), "-o", program]
                compiled = invoke(label_opt + ".compile", command)
                assert compiled.returncode == 0 and not compiled.stderr, compiled
                result = invoke(label_opt + ".native", [program])
                assert result.returncode == 0 and not result.stderr and result.stdout == expected, result

    for name, target in cases.items():
        source = str(root / "controls" / (name + ".nl"))
        checked = invoke(name + ".check", [compiler, "--check", source])
        emitted = invoke(name + ".c17", [compiler, source])
        if isinstance(target, str):
            existing, absent = temp / "existing.c", temp / "absent.c"
            existing.write_bytes(b"previous complete C\n")
            prior = existing.stat()
            named = invoke(name + ".named", [compiler, "--emit-c17-to", str(existing), source])
            missing = invoke(name + ".absent", [compiler, "--emit-c17-to", str(absent), source])
            for result in (checked, emitted, named, missing):
                assert result.returncode == 3 and not result.stdout and target.encode() in result.stderr, result
            assert existing.read_bytes() == b"previous complete C\n" and not absent.exists()
            after = existing.stat()
            assert (prior.st_ino, prior.st_mtime_ns, prior.st_ctime_ns) == (
                after.st_ino, after.st_mtime_ns, after.st_ctime_ns)
            print(name, target, "stdout empty and named output preserved")
            continue

        assert checked.returncode == 0 and not (checked.stdout or checked.stderr), checked
        assert emitted.returncode == 0 and emitted.stdout and not emitted.stderr, emitted
        if mode != "gate0" and name in ("named-some", "named-none", "nominal-fanout-control"):
            prior = root / "raw" / "gate0" / f"{name}.c17.stdout"
            assert prior.read_bytes() == emitted.stdout
        native(name + ".actual", emitted.stdout, b"")
        index, dst_first, direct, trace = target
        if index is not None:
            observer = (observe(emitted.stdout, index, 1, dst_first) if mode == "gate0"
                        else observe(emitted.stdout, index, 1, dst_first, direct, (1, 0)))
            native(name + ".observer", observer, trace)
        print(name, "CHECK/C17 and strict GCC/Clang O0/O2", trace.decode().splitlines())


if __name__ == "__main__":
    main(*sys.argv[1:])
