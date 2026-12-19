from pathlib import Path
import hashlib
import subprocess
import sys

root = Path(__file__).resolve().parent
compiler, clang, run = sys.argv[1:]
results = root / run
results.mkdir()
positive = [
    "inputs/all-normal-before.nl", "inputs/break-before.nl",
    "inputs/continue-before.nl", "inputs/loop-match-edges.nl",
    "inputs/mixed-if-edge.nl", "inputs/no-normal.nl",
    "adjacent/outer-if-guard.nl", "adjacent/direct-post-loan-match.nl",
]
rejected = {
    "inputs/loan-crossing.nl": "P14-CONTROL-CONTEXT",
    "inputs/return-arm.nl": "RESULT-MATCH-PROFILE",
    "inputs/wrong-arity.nl": "P14-CONTINUE-ARITY",
    "inputs/wrong-carry-type.nl": "P14-CONTINUE-TYPE",
    "inputs/wrong-break-type.nl": "P14-BREAK-TYPE",
    "inputs/changed-owner.nl": "P14-ITERATION-ESCAPE",
    "adjacent/wrong-outer-guard.nl": "USIZE-ADDITION-PRECISION",
}
existing_fence = [
    "adjacent/empty-loop-match.nl", "adjacent/empty-loop-outside-break.nl",
]
sentinel = b"/* previously published C17 */\n"


def file_identity(file):
    stats = file.stat()
    return (file.read_bytes(), stats.st_ino, stats.st_mtime_ns, stats.st_mode)


for path in positive + list(rejected) + existing_fence:
    source = root / path
    output = results / source.stem
    output.mkdir()
    old_c, absent = output / "named.c", output / "absent.c"
    old_c.write_bytes(sentinel)
    initial = file_identity(old_c)
    emitted = b""
    print(path, hashlib.sha256(source.read_bytes()).hexdigest(), flush=True)
    for name, flags in (
        ("check", ["--check"]),
        ("stdout", []),
        ("named", ["--emit-c17-to", old_c]),
        ("absent", ["--emit-c17-to", absent]),
    ):
        result = subprocess.run([compiler, *flags, source], capture_output=True, timeout=30)
        expected = 3 if path in rejected else 4 if path in existing_fence and name != "check" else 0
        (output / (name + ".stdout")).write_bytes(result.stdout)
        (output / (name + ".stderr")).write_bytes(result.stderr)
        print(f"  {name} {result.returncode}, {len(result.stdout)} stdout bytes", flush=True)
        assert result.returncode == expected, result
        if expected:
            code = rejected[path] if path in rejected else "V1-BACKEND-UNSUPPORTED"
            assert b"[" + code.encode() + b"]" in result.stderr, result
            assert not result.stdout
            assert file_identity(old_c) == initial and not absent.exists()
            assert {f.name for f in output.iterdir()} == {"named.c"} | {
                f"{phase}.{stream}"
                for phase, _ in [("check", []), ("stdout", []), ("named", []), ("absent", [])]
                for stream in ("stdout", "stderr")
                if (output / f"{phase}.{stream}").exists()
            }
            print(f"  {code}; named output preserved", flush=True)
        else:
            assert not result.stderr, result
            if name == "stdout":
                emitted = result.stdout
            else:
                assert not result.stdout, result
    if not emitted:
        continue
    assert emitted == old_c.read_bytes() == absent.read_bytes()
    exe = output / "native"
    for host in ("cc", clang):
        for optimization in ("-O0", "-O2"):
            subprocess.run(
                [host, "-std=c17", "-Wall", "-Wextra", "-Werror", "-pedantic-errors",
                 optimization, old_c, "-o", exe], check=True, timeout=30,
            )
            result = subprocess.run([exe], capture_output=True, timeout=12)
            assert result.returncode == 0 and not result.stderr and not result.stdout, result
            print(f"  {Path(host).name} strict {optimization} native PASS", flush=True)
    exe.unlink()
