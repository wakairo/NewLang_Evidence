from itertools import product
from pathlib import Path
import subprocess
import sys

directory = Path(__file__).resolve().parent
compiler = Path(sys.argv[1]).resolve()

def command(raw, name, *args):
    argv = [str(compiler), *map(str, args), str(raw / "source.pank")]
    result = subprocess.run(argv, capture_output=True, timeout=12)
    for suffix, payload in {
        "command": ("\n".join(argv) + "\n").encode(),
        "stdout": result.stdout,
        "stderr": result.stderr,
        "status": f"{result.returncode}\n".encode(),
    }.items():
        (raw / f"{name}.{suffix}").write_bytes(payload)
    return result

def identity(file):
    s = file.stat()
    return (s.st_ino, s.st_mtime_ns, s.st_ctime_ns, file.read_bytes())

print("init\tlow-fence\tmid-fence\thigh-fence\tmid-actual\thigh-actual\tclosing-lowers\tnative-oracle\tresult")
for initial, low, layers, mid_bias, high_bias in product(
        (8, 13), (2, 3, 4), (2, 3), (-1, 0, 1), (-1, 0, 1)):
    middle = low + 1
    high = middle + layers
    mid_next = low + mid_bias
    high_next = high - 1 + high_bias

    def next_value(cursor):
        if cursor < low:
            return 1
        if cursor > high:
            return high_next
        if cursor > middle:
            return mid_next
        return None

    # Either a constant Continue fires, or the loop exits. Values above
    # both the entry and highest comparison all select the same Continue.
    sample_end = max(initial, high) + 1
    solutions = [
        bound for bound in range(2, initial + 1)
        if all(next_value(n) is None or next_value(n) >= bound
               for n in range(bound, sample_end + 1))
    ]
    value = initial
    seen = set()
    while value >= 2 and value not in seen:
        seen.add(value)
        step = next_value(value)
        if step is None:
            break
        value = step
    oracle = value - 2 if next_value(value) is None and value >= 2 else None
    if solutions:
        assert oracle is not None, (initial, low, middle, high, mid_next, high_next, solutions)

    raw = directory / "cases" / f"{initial}-{low}-{middle}-{high}-{mid_next}-{high_next}"
    raw.mkdir()
    source = f"""fn main() -> unit {{
    let observed = loop (cursor = usize({initial})) {{
        let distance = cursor - usize(2);
        if (cursor < usize({low})) {{ continue(usize(1)); }}
        else {{ if (cursor > usize({high})) {{ continue(usize({high_next})); }}
               else {{ if (cursor > usize({middle})) {{ continue(usize({mid_next})); }}
                      else {{ break distance; }} }} }}
    }};
    assert(observed == usize({0 if oracle is None else oracle}));
    unit
}}
"""
    (raw / "source.pank").write_text(source)
    expected = 0 if solutions else 3
    checked = command(raw, "check", "--check")
    emitted = command(raw, "emit")
    old = raw / "old.c"
    old.write_bytes(b"prior output\x00\xff\n")
    before = identity(old)
    missing = raw / "missing.c"
    named = command(raw, "named", "--emit-c17-to", old)
    absent = command(raw, "absent", "--emit-c17-to", missing)
    assert not checked.stdout and not named.stdout and not absent.stdout
    assert all(p.returncode == expected for p in (checked, emitted, named, absent)), (
        raw, expected, checked.stderr, emitted.stderr)
    if expected == 3:
        assert all(b"[P14-CONTINUE-RANGE]" in p.stderr for p in (checked, emitted, named, absent))
        assert not emitted.stdout and identity(old) == before and not missing.exists()
    else:
        assert old.read_bytes() == missing.read_bytes() == emitted.stdout
    assert not list(raw.glob("*.tmp.*"))
    print(initial, low, middle, high, mid_next, high_next,
          ",".join(map(str, solutions)) or "-", oracle, expected, sep="\t", flush=True)
