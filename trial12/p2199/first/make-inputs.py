"""P-owned first source cases for adopted source candidate 977d5f7b."""
from pathlib import Path
from textwrap import dedent, indent
import hashlib
import json

root = Path(__file__).resolve().parent
work = root.parent.parent
sources = root / 'inputs'
header = 'struct Node { next: Option<ptr<Node>>, payload: u8, }\n\n'


def release(donor):
    return f'let OneBacking {{ allocation, raw }} = {donor};\ndeallocate(allocation, raw);'


def choose_tail(name, peer, explicit):
    result = f'return {name};' if explicit else name
    return release(peer) + '\n' + result


def select(then_return=False, else_return=False):
    first = indent(choose_tail('first', 'second', then_return), '    ')
    second = indent(choose_tail('second', 'first', else_return), '    ')
    return f'if (keep_first) {{\n{first}\n}} else {{\n{second}\n}}'


def helper(then_return=False, else_return=False):
    choice = select(then_return, else_return)
    if not (then_return and else_return):
        choice = 'let chosen = ' + choice + ';\nlet selected_again = chosen;\nselected_again'
    return ('fn choose_packet(keep_first: bool, first: OneBacking, '
            'second: OneBacking) -> OneBacking {\n'
            + indent(choice, '    ') + '\n}\n\n')


def main_block(content):
    none = indent(release('first') + '\nunit', ' ' * 16)
    some = indent(content + '\nunit', ' ' * 16)
    return ('fn main() -> unit {\n'
            '    match try_allocate_one<Node>() {\n'
            '        None => { unit },\n'
            '        Some(first) => {\n'
            '            match try_allocate_one<Node>() {\n'
            f'                None => {{\n{none}\n                }},\n'
            f'                Some(second) => {{\n{some}\n                }},\n'
            '            }\n        },\n    }\n}\n')


typed = dedent('''\
    let OneBacking { allocation, raw } = picked;
    let vacant = into_slot<Node>(raw);
    let domain = lifetime_domain();
    let p = loan_read(domain) { |stable|
        initialize(vacant, Node { next: Option<ptr<Node>>::None, payload: u8(43) }, stable)
    };
    let seen = loan_read(domain) { |stable|
        let reader = ref_from_ptr(read, p, stable);
        read(reader@payload)
    };
    let vacant_again = loan_exclusive_read(domain) { |ending|
        destroy(p, ending)
    };
    let full = erase_slot<Node>(vacant_again);
    finalize_domain(domain);
    deallocate(allocation, full);''')


def witness(keep_first, returned, direct=False):
    condition = f'let keep_first = usize({1 if keep_first else 3}) < usize(2);\n'
    choice = select() if direct else 'choose_packet(keep_first, first, second)'
    ddl = '' if direct else helper(*returned)
    terminal = release('picked') if direct else typed
    return header + ddl + main_block(condition + 'let picked = ' + choice + ';\n' + terminal)


def live(keep_first):
    src = (work / 'source/tests/fixtures/live_tail_packet_retained.nl').read_text()
    start = src.index('let policy=')
    end = src.index('                    let empty_h', start)
    return (src[:start] + indent(
        f'let keep_first = usize({1 if keep_first else 3}) < usize(2);\n'
        'let selected = if (keep_first) { packet } else {\n'
        '    let same = packet;\n    same\n};\n'
        'let LiveTail{owned_ptr,owned_allocation,owned_domain}=selected;\n'
        'receive_and_release_tail(owned_ptr,owned_allocation,owned_domain);\n',
        ' ' * 20) + src[end:])


oracle = []


def freeze(name, src, expected):
    data = src.encode()
    (sources / f'{name}.nl').write_bytes(data)
    oracle.append({'row': name, 'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest(),
                   'draft17.49_expected': expected})


for bool_actual in (True, False):
    word = str(bool_actual).lower()
    selected = 1 if bool_actual else 2
    release_order = [3-selected, selected]
    for row, returned, direct in (('N2-raw', (False, False), True),
                                  ('N2-typed', (False, False), False),
                                  ('R1-then', (True, False), False),
                                  ('R1-else', (False, True), False),
                                  ('R0', (True, True), False)):
        freeze(f'{row}-{word}', witness(bool_actual, returned, direct),
               f'CHECK/owned/C17/native. None releases [] or [1]. Both Some releases {release_order}. '
               f'Original {selected} is the actual result. '
               + ('Raw success; no typed occupancy.' if direct else 'Typed result read is 43; only selected original becomes typed.')
               + (' Observe selected real Return versus one normal edge.' if row.startswith('R1') else '')
               + (' Neither edge continues normally.' if row == 'R0' else ''))
    freeze(f'LT-same-{word}', live(bool_actual),
           'CHECK/owned/C17/native. Same real tail with alternate fresh binding, tail then independent head release.')

n2 = witness(True, (False, False), True)
line = 'let OneBacking { allocation, raw } = picked;'
freeze('SHAPE-rebind', n2.replace(line, 'let fresh = picked;\n                '
                               'let OneBacking { allocation, raw } = fresh;'),
       'Same effects as N2-raw-true through a fresh binding.')
freeze('NEG-JOIN', n2.replace('let OneBacking { allocation, raw } = first;\n                    deallocate(allocation, raw);\n                    second', 'unit;\n                    second'),
       'CHECK rejects unmatched availability at the ordinary IF normal join.')
r1 = witness(True, (True, False))
freeze('NEG-EXIT', r1.replace('    let OneBacking { allocation, raw } = second;\n        deallocate(allocation, raw);\n        return first;',
                            '    return first;'), 'CHECK rejects non-Discardable second original left on Return.')
freeze('NEG-REUSE', n2.replace(line, 'let duplicate = first;\n                ' + line),
       'CHECK rejects use of a consumed original.')
freeze('NEG-RAW', n2.replace('let OneBacking { allocation, raw } = second;\n                    deallocate(allocation, raw);\n                    first',
       'let OneBacking { allocation, raw } = second;\n'
       '                    let a2 = allocation;\n                    let r2 = raw;\n'
       '                    let OneBacking { allocation, raw } = first;\n'
       '                    deallocate(a2, raw);\n                    first'),
       'CHECK rejects an Allocation paired with a full raw grant from another original.')
(root / 'oracle.json').write_text(json.dumps(oracle, indent=2) + '\n')
