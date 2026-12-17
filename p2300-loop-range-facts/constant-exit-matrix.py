from hashlib import sha256
from itertools import product
from pathlib import Path
import subprocess
import sys

compiler = Path(sys.argv[1]).resolve()
root = Path(__file__).resolve().parent / "constant-exit-matrix"
root.mkdir()
source, existing, absent = (root / name for name in ("input.pank", "existing.c", "absent.c"))
sentinel = b"prior C\0\xff\n"
print("initial\thigh\tlow\tupper_next\tmiddle_next\tcopy\tclosed_floors\tcheck\tc17\tsha256")

for initial, (high, low), upper, mid, named in product(
    (0, 1, 4, 6, 8), ((5, 2), (6, 3)), (0, 1, 3, 6, 8), (0, 1, 3, 5), (False, True)
):
    # All header values >= floor may occur. The first Continue can always
    # enter, since high is strictly below the native usize maximum.
    solutions = [floor for floor in range(1, initial + 1)
                 if upper >= floor and (floor > high or mid >= floor)]
    receiver = "saved" if named else "cursor"
    bind = "        let saved = cursor;\n" if named else ""
    program = f"""fn main() -> unit {{
    let observed = loop (cursor = usize({initial})) {{
{bind}        let result = usize(24) / {receiver};
        if (cursor > usize({high})) {{ continue(usize({upper})); }}
        else {{
            if (cursor > usize({low})) {{ continue(usize({mid})); }}
            else {{ break result; }}
        }}
    }};
    observed;
    unit
}}
""".encode()
    source.write_bytes(program)
    existing.write_bytes(sentinel)
    saved = existing.stat()
    calls = {
        name: subprocess.run((compiler, *args, source), capture_output=True, timeout=5)
        for name, args in (("check", ("--check",)), ("c17", ()),
                           ("named", ("--emit-c17-to", existing)),
                           ("absent", ("--emit-c17-to", absent)))
    }
    check, c17, named_output, missing_output = (calls[name] for name in calls)
    expected = 0 if solutions else 3
    print(initial, high, low, upper, mid, int(named), ",".join(map(str, solutions)),
          check.returncode, c17.returncode, sha256(program).hexdigest(), sep="\t", flush=True)
    valid = (all(p.returncode == expected for p in calls.values()) and
             not (check.stdout or named_output.stdout or missing_output.stdout))
    if solutions:
        valid &= (bool(c17.stdout) and absent.is_file() and
                  existing.read_bytes() == absent.read_bytes() == c17.stdout and
                  all(not p.stderr for p in calls.values()))
    else:
        after = existing.stat()
        valid &= (not c17.stdout and existing.read_bytes() == sentinel and not absent.exists()
                  and (saved.st_ino, saved.st_mtime_ns) == (after.st_ino, after.st_mtime_ns))
    if not valid:
        for name, probe in calls.items():
            (root / (name + ".stdout")).write_bytes(probe.stdout)
            (root / (name + ".stderr")).write_bytes(probe.stderr)
            (root / (name + ".status")).write_text(f"{probe.returncode}\n")
        raise SystemExit("observed outcome differs from finite floor oracle")
    if absent.is_file():
        absent.unlink()
