"""Freeze independent variations and pre-execution allocation-event expectations."""
import json
from pathlib import Path
import sys

advisor, dest = (Path(x) for x in sys.argv[1:])
dest.mkdir(exist_ok=True)
matrix = {}

def rewrite(group, name, output, replacements, traces=None, reject=None, base=None):
    source = advisor / group / (name + '.nl')
    content = source.read_text()
    for old, new in replacements:
        assert content.count(old) == 1, (source, old)
        content = content.replace(old, new)
    (dest / (output + '.nl')).write_text(content)
    matrix[output] = {'source': str(source.relative_to(advisor)), 'runtime': traces,
                      'reject': reject, 'base': base}

def two(arm, size):
    order = 'F2 F1' if arm == 'left' else 'F1 F2'
    return {
        '0': f'A1:{size} A2:{size} {order}',
        '1': f'N1:{size} A2:{size} F2',
        '2': f'A1:{size} N2:{size} F1',
        '3': f'N1:{size} N2:{size}',
    }

for kind, size in [('own', '1'), ('heap', '4x1')]:
    choose = 'choose-one/' + kind
    variant = 'variants/' + kind
    main = 'new-programs/' + kind
    for name, params, arm in (
        ('left', 'true, false', 'left'), ('right', 'false, false', 'right'),
        ('inner', 'false, true', 'left')):
        want = 5 if arm == 'left' else 6
        rewrite(variant, 'v4_nested_if_minimal', f'{kind}-v4-{name}', [
            ('f(a, b, true, false)', f'f(a, b, {params})'),
            ('assert(n <= u8(6))', f'assert(n == u8({want}) || n == u8(0))'),
        ], two(arm, size))
    for name, params, arm in (
        ('left-skip', 'false, true', 'right'),
        ('right-false', 'true, false', 'right'),
        ('both-true', 'true, true', 'left')):
        want = 5 if arm == 'left' else 6
        rewrite(variant, 'v5_nested_as_and', f'{kind}-v5-{name}', [
            ('f(a, b, true, false)', f'f(a, b, {params})'),
            ('assert(n <= u8(6))', f'assert(n == u8({want}) || n == u8(0))'),
        ], two(arm, size))
    for want, selector, arm in [(5, 'true', 'left'), (6, 'false', 'right')]:
        rewrite(choose, 'n3_choose_then_return', f'{kind}-n3-{arm}', [
            ('f(true);', f'f({selector});'),
            ('assert(n <= u8(6))', f'assert(n == u8({want}) || n == u8(0))'),
        ], two(arm, size))
    for name, keep, want in [('keep', 'true', 5), ('close', 'false', 0)]:
        rewrite(variant, 'v8_keep_or_close_in_match', f'{kind}-v8-{name}', [
            ('f(open_letter(u8(5)), false)', f'f(open_letter(u8(5)), {keep})'),
            ('assert(n == u8(0))', f'assert(n == u8({want}) || n == u8(0))'),
        ], {'0': f'A1:{size} F1', '1': f'N1:{size}'})
    for keep in (False, True):
        literal = 'true' if keep else 'false'
        tail = 'let n = close_letter(Cabinet::Sealed(p));'
        old = 'fn main() -> unit { match f(open_letter(u8(5)), false) { Lost => { unit }, Held(p) => { ' + tail + ' unit }, } }'
        new = '''fn main() -> unit {
    let mark = match f(open_letter(u8(5)), CALL_KEEP) {
        Lost => { usize(3) },
        Held(p) => { let n = close_letter(Cabinet::Sealed(p)); assert(n == u8(5)); usize(5) },
    };
    match try_heap_array<u8>(mark) {
        None => { unit },
        Some(marker) => { release_heap(marker) },
    }
}'''.replace('CALL_KEEP', literal)
        rewrite(main, 'd05_rewrap_conditional_close', f'{kind}-d05-{literal}', [(old, new)], {
            '0': f'A1:{size} F1 A2:{5 if keep else 3}x1 F2',
            '1': f'N1:{size} A2:3x1 F2',
        })
    guard = '''fn probe() -> bool {
    match try_heap_array<u8>(usize(2)) {
        None => { false },
        Some(owner) => { release_heap(owner); true },
    }
}

fn f(a: Cabinet, b: Cabinet, p: bool)'''
    for enabled in (False, True):
        literal = 'true' if enabled else 'false'
        expected = {
            '0': f'A1:{size} A2:{size} A3:2x1 F3 F2 F1',
            '4': f'A1:{size} A2:{size} N3:2x1 F1 F2',
        } if enabled else {
            '0': f'A1:{size} A2:{size} F1 F2',
            '4': f'A1:{size} A2:{size} F1 F2',
        }
        rewrite(variant, 'v5_nested_as_and', f'{kind}-v5-probe-{literal}', [
            ('fn f(a: Cabinet, b: Cabinet, p: bool, q: bool)', guard),
            ('p && q', 'p && probe()'),
            ('f(a, b, true, false)', f'f(a, b, {literal})'),
        ], expected)
    rewrite(main, 'e01_retry_until_open', f'{kind}-e01-original', [], {
        '0': f'A1:{size} F1', '1': f'N1:{size} A2:{size} F2',
        '3': f'N1:{size} N2:{size} A3:{size} F3',
        '7': f'N1:{size} N2:{size} N3:{size}',
    })
    rewrite(main, 'e01_retry_until_open', f'{kind}-e01-drop-return', [
        ('return Cabinet::Sealed(p);', 'return Cabinet::Vacant;'),
    ], reject=['P5-SCOPE-OBLIGATION'])

rewrite('new-programs/own', 'e03_carry_param_owner', 'own-e03-original', [], {
    '0': 'A1:1 F1', '1': 'N1:1',
})
rewrite('new-programs/own', 'e03_carry_param_owner', 'own-e03-end-before-break', [
    ('else { break c; }', 'else { let ended = close_letter(c); break c; }'),
], reject=['P3-USE-AFTER-CONSUME'])
rewrite('new-programs/own', 'e01_retry_until_open', 'own-e01-visible-result', [
    ('fn main() -> unit { let c = f(); let n = close_letter(c); assert(n <= u8(2)) }',
     '''fn main() -> unit {
    let mark = match f() {
        Vacant => { usize(9) },
        Sealed(p) => {
            let code = close_letter(Cabinet::Sealed(p));
            usize(code) + usize(3)
        },
    };
    match try_heap_array<u8>(mark) {
        None => { unit },
        Some(marker) => { release_heap(marker) },
    }
}'''),
], {'0': 'A1:1 F1 A2:3x1 F2', '1': 'N1:1 A2:1 F2 A3:4x1 F3',
    '3': 'N1:1 N2:1 A3:1 F3 A4:5x1 F4', '7': 'N1:1 N2:1 N3:1 A4:9x1 F4'})
(dest / 'plan.json').write_text(json.dumps(matrix, indent=2, sort_keys=True) + '\n')
