"""Pin the final-head regressions from the preceding public figures and current sources."""
import json
from pathlib import Path
import sys

root, dest = (Path(a) for a in sys.argv[1:])
dest.mkdir(exist_ok=True)
old = root / 'prev-public' / 'inputs'
plan = json.loads((old / 'plan.json').read_text())
for name in plan:
    body = (old / (name + '.nl')).read_bytes()
    (dest / (name + '.nl')).write_bytes(body)
normal = [0, '-', 0, '-']
for name in ('different-c17', 'different-c17-p'):
    plan[name]['expected']['head'] = normal
    plan[name]['native'] = plan['finish-each-arm']['native']

def add(name, source, runs=None, expected=normal):
    (dest / (name + '.nl')).write_text(source)
    plan[name] = dict(entry='main', native=runs, expected={'head': expected})

events = [
    "A1:1 A2:1 A3:2x1 F3 F2 F1",
    "N1:1 A2:1 A3:2x1 F3 F2",
    "A1:1 N2:1 A3:2x1 F3 F1",
    "N1:1 N2:1 A3:2x1 F3",
    "A1:1 A2:1 N3:2x1 F1 F2",
    "N1:1 A2:1 N3:2x1 F2",
    "A1:1 N2:1 N3:2x1 F1",
    "N1:1 N2:1 N3:2x1",
]
values = [5, 0, 5, 0, 6, 6, 1, 1]
pub = root / 'public'
for value in (0, 1, 5, 6):
    source = pub / 'c' / 'distinct-tags' / f'tag-value-{value}.nl'
    add(f'tag-value-{value}', source.read_text(), {
        str(mask): events[mask] for mask, got in enumerate(values) if got == value
    })
p = pub / 'p' / 'inputs'
for name, masks in [
    ('both-paths', list(range(8))),
    ('vacant-zero', [1, 3]),
    ('denied-one', [2, 3]),
    ('denied-payload-one', [2]),
    ('denied-one-scratch-failure', [7]),
    ('vacant-zero-scratch-failure', [7]),
]:
    add(name, (p / (name+'.nl')).read_text(), {str(i):events[i] for i in masks})
body = (p / 'both-paths.nl').read_text()
marker = "let x = close_letter(b);"
assert body.count(marker) == 1
join = [3, 'P6-AVAILABILITY-JOIN', 3, 'P6-AVAILABILITY-JOIN']
add('finite-tag-leak', body.replace(marker, 'unit;'), expected=join)

unit = root / 'sources' / 'head' / 'tests' / 'p2557' / 'after_calls.py'
before, separator, _ = unit.read_text().partition('with ThreadPoolExecutor(4) as pool:')
assert separator
state = {}
saved = sys.argv
try:
    sys.argv = [str(unit), 'unused-compiler']
    exec(compile(before, str(unit), 'exec'), state)
finally:
    sys.argv = saved
define = state['condition']
swap = state['SWAP_FLAGS']
prefix = state['LIBRARY']
main = "\nfn main() -> unit { unit }\n"
add('swap-known-false', prefix + define(swap) + main, {'0': ''})
add('swap-unknown-bool', prefix + define(swap, initial='c') + main,
    expected=[3, 'SPAN-ELEMENT-BOUNDS', 3, 'SPAN-ELEMENT-BOUNDS'])
add('swap-known-false-real-call', prefix + define(swap) + '''
fn main() -> unit {
    match try_heap_array<u8>(usize(4)) {
        None => { unit },
        Some(a) => {
            let answer = loan_read(a) { |r| tried(true, usize(9), array_span(r)) };
            assert(answer == u8(0));
            release_heap(a)
        },
    }
}
''', {'0': 'A1:4x1 F1', '1': 'N1:4x1'})
(dest / 'plan.json').write_text(json.dumps(plan, indent=2, sort_keys=True) + '\n')
