import subprocess
from pathlib import Path
import sys

repo = Path('/workspace/scratch/p2344/source')
out = Path(__file__).parent
flag = 'struct Flags { true: bool, false: bool }\n'
sum_decl = 'sum Flag { true, false }\n'
decode = 'fn decode(flag: Flag) -> bool { match flag { true => { true }, false => { false } } }\n'
invert = 'fn True(False: bool) -> bool { if (False) { return false; } else { true } }\n'
cases = {
    'literal-if': 'fn main() -> unit { let selected = if (false) { false } else { true }; assert(selected); unit }',
    'single-invert': invert+'fn main() -> unit { let x = True(false); assert(x); unit }',
    'two-invert': invert+'fn main() -> unit { let x = True(false); let y = True(true); x; y; unit }',
    'invert-tail': invert.replace('return false;', 'false')+'fn main() -> unit { let x = True(false); let y=True(true); x; y; unit }',
    'one-decode': sum_decl+decode+'fn main() -> unit { let decoded=decode(Flag::true); assert(decoded); unit }',
    'two-decode': sum_decl+decode+'fn main() -> unit { let x=decode(Flag::true); let y=decode(Flag::false); x; y; unit }',
    'labels-only': flag+'fn main() -> unit { let a=Flags{true:true,false:false}; assert(a@true); let f=a@false; f; unit }',
    'helper-field': flag+invert+'fn main() -> unit { let a=Flags{true:true,false:false}; let x=True(a@true); let y=True(a@false); x; y; unit }',
    'bare-pair': 'fn main() -> unit { true; false; assert(true); unit }',
    'logic': 'fn main() -> unit { let left = true; let right = true; assert(left && right); unit }',
    'cast-from-bool': 'fn main() -> unit { let x = u8(true); x; unit }',
    'cast-to-bool': 'fn main() -> unit { let x = bool(u8(1)); x; unit }',
    'numeric-if': 'fn main() -> unit { if (u8(1)) { unit } else { unit } }',
    'bool-pattern': 'fn main() -> unit { match false { false => { unit }, true => { unit } }; unit }',
    'complete': (repo / 'tests/p2344/bool.nl').read_text(),
}
for name, source in cases.items():
    path = out / (name + '.nl')
    path.write_text(source + '\n')
    parts = [name]
    for variant, binary in zip(('base', 'candidate'), sys.argv[1:], strict=True):
        for stage, args in (('check', ['--check']), ('c17', [])):
            result = subprocess.run([binary, *args, path], capture_output=True, timeout=30)
            (out / f'{name}.{variant}.{stage}.stdout').write_bytes(result.stdout)
            (out / f'{name}.{variant}.{stage}.stderr').write_bytes(result.stderr)
            parts.append(f'{variant}-{stage} {result.returncode} {result.stderr.decode().splitlines()[0] if result.stderr else ""}')
    print(' | '.join(parts), flush=True)
