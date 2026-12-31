"""Freeze independent expectations for public field, owner, and ABI controls."""
import json
from pathlib import Path
import sys

root, out = (Path(a) for a in sys.argv[1:])
out.mkdir(exist_ok=True)
items = {}

def case(name, original, changes=(), *, runs=None, kind='main',
         expect=None, symbol=None):
    text = (root / original).read_text()
    for before, after in changes:
        assert text.count(before) == 1, (original, before)
        text = text.replace(before, after)
    (out / (name + '.nl')).write_text(text)
    items[name] = dict(original=original, entry=kind, native=runs,
                       expected=expect, symbol=symbol)

normal = [0, '-', 0, '-']
def refused(code): return [3, code, 3, code]
def both(base, head): return {'base': base, 'head': head}
span = refused('SPAN-ELEMENT-BOUNDS')
ptype = refused('SPAN-INDEX-TYPE')
precision = refused('P13-JOIN-PRECISION')
wide_narrow = {
    '0': 'A1:13x1 A2:4x1 F2 F1 A3:13x1 A4:4x1 F3 F4',
    '1': 'N1:13x1 A2:13x1 A3:4x1 F2 F3',
    '2': 'A1:13x1 N2:4x1 F1 A3:13x1 A4:4x1 F3 F4',
    '4': 'A1:13x1 A2:4x1 F2 F1 N3:13x1',
    '8': 'A1:13x1 A2:4x1 F2 F1 A3:13x1 N4:4x1 F3',
}
for file in ('selected-owner-field', 'direct-control', 'length-guard-control'):
    case(file, f'2653/{file}.nl', runs=wide_narrow,
         expect=both(normal if file == 'length-guard-control' else span, normal))
s = '2653/selected-owner-field.nl'
obs = 'let observed = through_copy(flag);'
case('unrelated-copy', s, [(obs, 'let observed = true;')], expect=both(span, span))
case('wrong-wide-boundary', s, [('element(s, usize(12))', 'element(s, usize(13))')],
     expect=both(span, span))
case('wrong-narrow-boundary', s, [('element(s, usize(3))', 'element(s, usize(4))')],
     expect=both(span, span))
case('bad-index-unreached', s, [
    (obs, 'let observed = false;'), ('element(s, usize(12))', 'element(s, false)')],
     expect=both(ptype, ptype))
case('unknown-copy-owner-score', s, [
    ('                    discard(chosen);\n                    found',
     '''                    let score = chosen@score;
                    discard(chosen);
                    if (found == u8(0)) { score } else { u8(99) }'''),
    ('''fn main() -> unit {
    let a = inspect(true);
    let b = inspect(false);
    assert(a == u8(0) && b == u8(0));
}''',
     '''fn decide() -> bool {
    match try_heap_array<u8>(usize(2)) {
        None => { false },
        Some(temp) => { release_heap(temp); true },
    }
}
fn main() -> unit {
    let flag = decide();
    let score = inspect(flag);
    if (flag) { assert(score == u8(1) || score == u8(0)) }
    else { assert(score == u8(2) || score == u8(0)) }
}'''),
], runs={
    '0': 'A1:2x1 F1 A2:13x1 A3:4x1 F3 F2',
    '1': 'N1:2x1 A2:13x1 A3:4x1 F2 F3',
    '2': 'A1:2x1 F1 N2:13x1', '3': 'N1:2x1 N2:13x1',
    '4': 'A1:2x1 F1 A2:13x1 N3:4x1 F2', '5': 'N1:2x1 A2:13x1 N3:4x1 F2',
}, expect=both(span, normal))

reached = {
    '0': 'A1:1 A2:1 A3:2x1 F3 F2 F1',
    '1': 'N1:1 A2:1 A3:2x1 F3 F2',
    '2': 'A1:1 N2:1 A3:2x1 F3 F1',
    '3': 'N1:1 N2:1 A3:2x1 F3',
    '4': 'A1:1 A2:1 N3:2x1 F1 F2',
    '5': 'N1:1 A2:1 N3:2x1 F2',
    '6': 'A1:1 N2:1 N3:2x1 F1',
    '7': 'N1:1 N2:1 N3:2x1',
}
s = 'p/inputs/own-v5-probe-true.nl'
for name, op, left in [('and-right', '&&', 'true'), ('or-right', '||', 'false'),
                       ('and-skip', '&&', 'false'), ('or-skip', '||', 'true')]:
    use_right = (op == '&&') == (left == 'true')
    order = 'F2 F1' if left == 'true' else 'F1 F2'
    traces = reached if use_right else {
        '0': f'A1:1 A2:1 {order}', '1': 'N1:1 A2:1 F2',
        '2': 'A1:1 N2:1 F1', '3': 'N1:1 N2:1', '4': f'A1:1 A2:1 {order}',
    }
    case(name, s, [('p && probe()', f'p {op} probe()'),
                  ('f(a, b, true)', f'f(a, b, {left})')],
         runs=traces, expect=both(precision if use_right else normal, normal))
join = refused('P6-AVAILABILITY-JOIN')
case('owner-end-forgotten', s, [('let x = close_letter(b); a', 'unit; a')],
     expect=both(join, join))
for label, source in [('different-c17', 'm/owner-effectful-incompatible-c17.nl'),
                      ('different-c17-p', 'p/inputs/owner-effectful-incompatible-c17.nl')]:
    case(label, source, expect=both(precision, [0, '-', 4, 'V1-BACKEND-UNSUPPORTED']))
case('finish-each-arm', 'm/finish-in-each-arm.nl', runs={
    '0': 'A1:1 A2:1 A3:2x1 F3 F2 F1',
    '1': 'N1:1 A2:1 A3:2x1 F3 F2',
    '2': 'A1:1 N2:1 F1', '3': 'N1:1 N2:1',
    '4': 'A1:1 A2:1 N3:2x1 F1 F2',
    '5': 'N1:1 A2:1 N3:2x1 F2', '6': 'A1:1 N2:1 F1', '7': 'N1:1 N2:1',
}, expect=both(normal, normal))
for kind, name, symbol, expect in (
    ('library', 'export-owner', 'owner_result', precision),
    ('library', 'export-copy', 'echo_u8', normal),
    ('u8', 'experimental-owner', 'owner_result', [0, '-', 3, 'P13-JOIN-PRECISION']),
    ('u8', 'experimental-copy', 'echo_u8', normal),
):
    case(name, f'p/inputs/{name}.nl', kind=kind, symbol=symbol, expect=both(expect, expect))
(out / 'plan.json').write_text(json.dumps(items, sort_keys=True, indent=2) + '\n')
