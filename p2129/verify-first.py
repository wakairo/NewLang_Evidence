"""Re-run the independent P2129 controls while observing the emitted program."""
from pathlib import Path
import os
import runpy
import subprocess
import sys


def main(compiler, suite, evidence, clang, temp):
    root = Path(__file__).resolve().parent
    evidence, temp = Path(evidence), Path(temp)
    cases = {
        "array-first-some": (2, False, b"actual operand\nSome 81\nwrite 1 13 81\ndisplay 81\npost 167 81\n"),
        "destination-first-some": (2, True, b"actual operand\nSome 81\nwrite 1 13 81\ndisplay 81\npost 167 81\n"),
        "destination-first-none": (3, True, b"actual operand\nNone\ndisplay 29\npost 167 13\n"),
        "nominal-literal": (None, False, b""),
        "destination-late": "ARRAY4-FORM-UNSUPPORTED",
        "destination-first-wrong-write-root": "ARRAY4-FORM-UNSUPPORTED",
        "destination-first-bounds": "ARRAY4-INDEX-BOUNDS",
        "nominal-named": "NOMINAL-BODY-PROFILE",
    }
    observed = runpy.run_path(suite)["observed"]

    def invoke(label, args):
        path = evidence / label
        result = subprocess.run(args, capture_output=True, timeout=45)
        path.with_suffix(path.suffix + ".stdout").write_bytes(result.stdout)
        path.with_suffix(path.suffix + ".stderr").write_bytes(result.stderr)
        path.with_suffix(path.suffix + ".status").write_text(str(result.returncode) + "\n")
        path.with_suffix(path.suffix + ".command").write_text(repr(args) + "\n")
        return result

    for name, expected in cases.items():
        source = str(root / "controls" / (name + ".nl"))
        case = "first-" + name
        check = invoke(case + ".check", [compiler, "--check", source])
        generated = invoke(case + ".c17", [compiler, source])
        if isinstance(expected, str):
            out, absent = temp / "existing.c", temp / "absent.c"
            out.write_bytes(b"existing complete output\n")
            identity = out.stat()
            named = invoke(case + ".named", [compiler, "--emit-c17-to", str(out), source])
            unnamed = invoke(case + ".absent", [compiler, "--emit-c17-to", str(absent), source])
            for got in (check, generated, named, unnamed):
                assert got.returncode == 3 and not got.stdout and expected.encode() in got.stderr, got
            assert out.read_bytes() == b"existing complete output\n" and not absent.exists()
            after = out.stat()
            assert (after.st_ino, after.st_mtime_ns, after.st_ctime_ns) == (
                identity.st_ino, identity.st_mtime_ns, identity.st_ctime_ns
            )
            print(name, expected, "stdout empty, existing and absent output preserved")
            continue
        assert check.returncode == 0 and not check.stderr and not check.stdout, check
        assert generated.returncode == 0 and not generated.stderr and generated.stdout, generated
        if name in ("array-first-some", "nominal-literal"):
            old = root / "raw" / "gate0-measurement" / (name + ".c17.stdout")
            assert generated.stdout == old.read_bytes(), name
        index, destination_first, trace = expected
        tests = [("raw", generated.stdout, b"")]
        if index is not None:
            tests.append(("observed", observed(generated.stdout, index, 1, destination_first), trace))
        for label, content, output in tests:
            c_file = evidence / f"{case}.{label}.c"
            c_file.write_bytes(content)
            native = str(temp / "generated")
            for host in ("/usr/bin/gcc", clang):
                host_name = os.path.basename(host)
                for opt in ("-O0", "-O2"):
                    run = f"{case}.{label}.{host_name}.{opt[1:]}"
                    compiled = invoke(run + ".build", [host, "-std=c17", "-pedantic-errors",
                                      "-Wall", "-Wextra", "-Werror", opt, str(c_file), "-o", native])
                    assert compiled.returncode == 0 and not compiled.stderr, compiled
                    result = invoke(run + ".native", [native])
                    assert result.returncode == 0 and not result.stderr and result.stdout == output, result
        print(name, "CHECK/C17/strict GCC-Clang O0/O2", trace.decode().splitlines())


if __name__ == "__main__":
    main(*sys.argv[1:])
