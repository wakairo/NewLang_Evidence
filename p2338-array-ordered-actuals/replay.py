import hashlib
import json
from pathlib import Path
import resource
import signal
import subprocess
import sys


def execute(directory, key, argv, expectation):
    result = subprocess.run(argv, capture_output=True, timeout=120)
    (directory / (key + ".stdout")).write_bytes(result.stdout)
    (directory / (key + ".stderr")).write_bytes(result.stderr)
    (directory / (key + ".json")).write_text(json.dumps({
        "argv": [str(arg) for arg in argv], "exit": result.returncode,
    }) + "\n")
    assert result.returncode == expectation, (key, result)
    return result


def observe(directory, driver, source, compilers, expected_native):
    directory.mkdir(parents=True)
    original = source.read_bytes()
    (directory / "source.sha256").write_text(hashlib.sha256(original).hexdigest() + "\n")
    assert not execute(directory, "check", [driver, "--check", source], 0).stdout
    c = execute(directory, "emit", [driver, source], 0).stdout
    assert c
    gen = directory / "generated.c"
    gen.write_bytes(c)
    named = directory / "named.c"
    named.write_bytes(b"/* previous output */\n")
    assert not execute(directory, "named", [driver, "--emit-c17-to", named, source], 0).stdout
    assert named.read_bytes() == c
    (directory / "c17.sha256").write_text(hashlib.sha256(c).hexdigest() + "\n")
    for compiler in compilers:
        for optimization in ["-O0", "-O2"]:
            key = compiler.name + optimization
            exe = directory / key
            built = execute(directory, key + ".compile", [
                compiler, "-std=c17", "-pedantic-errors", "-Wall", "-Wextra",
                "-Werror", optimization, gen, "-o", exe,
            ], 0)
            assert not (built.stdout or built.stderr)
            measured = execute(directory, key + ".native", [exe], expected_native)
            assert not measured.stdout
            if expected_native:
                assert measured.stderr == b"NewLang: assertion failed\n", measured
            else:
                assert not measured.stderr
            exe.unlink()
            print(directory.name, key, measured.returncode, flush=True)
    assert source.read_bytes() == original


if __name__ == "__main__":
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    home = Path(__file__).resolve().parent
    hosts = [Path(arg) for arg in sys.argv[1:]]
    old = home.parent / "bwork" / "newlangc"
    new = home / "build" / "newlangc"
    inputs = [home.parent / "prep" / "subspan-order.nl"]
    inputs.extend(home / "source" / "tests" / "p2338" / f"ordered-subspan-{action}.nl"
                  for action in ["replace", "read"])
    for phase, binary, subset, native in [
        ("original-replay", old, inputs[:2], -signal.SIGABRT),
        ("repair", new, inputs, 0),
    ]:
        for source in subset:
            observe(home / "raw" / "order-replay" / phase / source.stem,
                    binary, source, hosts, native)
    assert (home / "raw" / "order-replay" / "original-replay" / inputs[0].stem /
            "generated.c").read_bytes() == (home.parent / "raw" / "subspan-order-pre.emit-out").read_bytes()
