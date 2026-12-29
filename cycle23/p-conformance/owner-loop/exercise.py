"""Retain ordinary CHECK, C17, and native evidence for the candidate."""
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys


CASES = {
    "rebuild-owner-continue": ("P14-LOOP-CARRY", None),
    "owner-two-continues": ("P14-LOOP-CARRY", None),
    "rebuild-owner-outside-control": (None, None),
    "owner-continue-replacement": ("P14-LOOP-CARRY", "P14-LOOP-CARRY"),
    "owner-continue-duplicate": ("P3-USE-AFTER-CONSUME", "P3-USE-AFTER-CONSUME"),
    "owner-continue-unsettled": ("P14-LOOP-CARRY", "P5-SCOPE-OBLIGATION"),
    "owner-break-replacement": ("P14-LOOP-CARRY", "P14-LOOP-PRECISION"),
    "owner-second-iteration-overflow": ("P14-LOOP-CARRY", "USIZE-ADDITION-PRECISION"),
    "scalar-second-iteration-overflow": ("USIZE-ADDITION-PRECISION", "USIZE-ADDITION-PRECISION"),
    "copy-product-second-iteration-overflow": ("USIZE-ADDITION-PRECISION", "USIZE-ADDITION-PRECISION"),
    "owner-overflow-outside-loop": ("USIZE-ADDITION-OVERFLOW", "USIZE-ADDITION-OVERFLOW"),
    "canonical-helper": ("SUM-PAYLOAD-PROFILE", "SUM-PAYLOAD-PROFILE"),
}
MODES = {
    "O0": ["-O0"],
    "O2": ["-O2"],
    "asan-ubsan": ["-O1", "-g", "-fno-pie", "-no-pie", "-fsanitize=address,undefined", "-fno-sanitize-recover=all"],
}
SENTINEL = b"named output remains intact\n"


def run(output, name, *command):
    result = subprocess.run(command, capture_output=True, check=False, timeout=60)
    (output / f"{name}.stdout").write_bytes(result.stdout)
    (output / f"{name}.stderr").write_bytes(result.stderr)
    return result


def require(result, expected, context):
    diagnostic = re.search(rb"^.*?error\([^)]*\)\[([A-Z0-9-]+)\]", result.stderr, re.M)
    first = diagnostic[1].decode() if diagnostic else None
    if result.returncode != (3 if expected else 0) or first != expected:
        raise RuntimeError((context, expected, result.returncode, result.stderr))
    return {"exit": result.returncode, "first_diagnostic": first}


def main():
    baseline, candidate, gcc, clang, source_root, output = map(Path, sys.argv[1:])
    output.mkdir()
    records = {}
    for number, compiler in enumerate((baseline, candidate)):
        label = ("base", "candidate")[number]
        directory = output / label
        directory.mkdir()
        records[label] = version = {"sha256": sha256(compiler.read_bytes()).hexdigest(), "cases": {}}
        for name, expected in CASES.items():
            code = expected[number]
            source = source_root / f"{name}.nl"
            generated = directory / f"{name}.c"
            check = run(directory, f"{name}.check", compiler, "--check", source)
            emit = run(directory, f"{name}.c17", compiler, "--emit-c17-to", generated, source)
            version["cases"][name] = case = {
                "source_sha256": sha256(source.read_bytes()).hexdigest(),
                "check": require(check, code, (name, "CHECK")),
                "c17": require(emit, code, (name, "C17")),
            }
            if code:
                if generated.exists() or emit.stdout:
                    raise RuntimeError((name, "unexpected generated output"))
                generated.write_bytes(SENTINEL)
                retained = run(directory, f"{name}.named", compiler, "--emit-c17-to", generated, source)
                require(retained, code, (name, "named C17"))
                if generated.read_bytes() != SENTINEL:
                    raise RuntimeError((name, "named C17 output changed"))
                generated.unlink()
                case["named_output_preserved"] = True
                continue
            case["c_sha256"] = sha256(generated.read_bytes()).hexdigest()
            case["native"] = []
            for cc in (gcc, clang):
                for mode, flags in MODES.items():
                    key = f"{name}.{cc.name}.{mode}"
                    binary = directory / key
                    built = run(directory, f"{key}.build", cc, "-std=c17", "-pedantic-errors", *flags, generated, "-o", binary)
                    require(built, None, (name, cc.name, mode, "host C17"))
                    native = run(directory, f"{key}.native", binary)
                    require(native, None, (name, cc.name, mode, "native"))
                    case["native"].append({"compiler": cc.name, "mode": mode, "exit": native.returncode})
                    binary.unlink()
    (output / "status.json").write_text(json.dumps(records, indent=2) + "\n")


if __name__ == "__main__":
    main()
