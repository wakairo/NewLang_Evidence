import hashlib
from pathlib import Path
import subprocess
import sys

tests = {
    "false-value": "fn main() -> unit { let flag = false; flag; unit }",
    "if-bool": "fn main() -> unit { let flag = if (true) { false } else { true }; flag; unit }",
    "function": "fn invert(b: bool) -> bool { if (b) { false } else { true } }\nfn main() -> unit { let f = invert(true); let t = invert(false); f; t; unit }",
    "assert": "fn main() -> unit { assert(true); unit }",
    "local-name": "fn main() -> unit { let true = u8(1); true; unit }",
    "function-name": "fn false() -> unit { unit }\nfn main() -> unit { false(); unit }",
    "case-distinct": "fn True(False: u8) -> u8 { False }\nfn main() -> unit { let answer = True(u8(44)); answer; unit }",
    "call-true": "fn main() -> unit { true(); unit }",
    "byte-cast": "fn main() -> unit { let x = bool(u8(1)); x; unit }",
    "field-label": "struct Flags { true: bool, false: bool }\nfn main() -> unit { let a = Flags{true: true, false: false}; let one = a@true; let two = a@false; one; two; unit }",
    "sum-label": "sum State { true, false }\nfn main() -> unit { let state = State::false; let flag = match (state) { State::true => { true }, State::false => { false } }; flag; unit }",
    "array-field": "struct Packet { scalars: Array<u8,2> }\nfn main() -> unit { unit }",
    "array4-field": "struct Packet { scalars: Array<u8,4> }\nfn main() -> unit { unit }",
    "array-local": "fn main() -> unit { let sample = Array<u8,2>{u8(42), u8(79)}; sample; unit }",
    "ordinary-field": "struct Packet { scalar: u8 }\nfn main() -> unit { let p = Packet{scalar:u8(19)}; let value=p@scalar; value; unit }",
}
binary = sys.argv[1]
out = Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
for name, text in tests.items():
    source = out / (name + ".nl")
    source.write_text(text + "\n")
    row = [name, str(source.stat().st_size), hashlib.sha256(source.read_bytes()).hexdigest()]
    for layer, args in (('check', ['--check']), ('c17', [])):
        got = subprocess.run([binary, *args, source], capture_output=True, timeout=12)
        (out / (name + "." + layer + ".stdout")).write_bytes(got.stdout)
        (out / (name + "." + layer + ".stderr")).write_bytes(got.stderr)
        row.extend([str(got.returncode), got.stderr.decode().splitlines()[0].split(': error')[-1] if got.stderr else "-"])
    print(*row, sep="\t", flush=True)
