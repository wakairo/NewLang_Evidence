"""T2 の Pank ソースを1つの骨格から作る。変種ごとの差は variants の辞書だけにある。"""
import sys, pathlib
out = pathlib.Path(sys.argv[1])
O = 'Option<ptr<Node>>'
def node(n, k):  # 確保の後の初期化
    return f'''let OneBacking {{ allocation, raw }} = grant_{n};
let allocation_{n} = allocation;
let empty_{n} = into_slot<Node>(raw);
let {n} = loan_read(life) {{ |s|
    initialize(empty_{n}, Node {{ next: {O}::None, prev: {O}::None, spare: {O}::None, payload: u8({k}) }}, s)
}};
'''
def end(n):
    return f'''let vacant_{n} = loan_exclusive_read(life) {{ |ending| destroy({n}, ending) }};
let full_{n} = erase_slot<Node>(vacant_{n});
deallocate(allocation_{n}, full_{n});
'''
def rd(v, p, f): return f'let {v} = loan_read(life) {{ |s| let r = ref_from_ptr(read, {p}, s); read(r@{f}) }};\n'
def wr(v, p, f, x): return f'let {v} = loan_read(life) {{ |s| let w = ref_from_ptr(write, {p}, s); replace(w@{f}, {x}) }};\n'
def some(p): return f'{O}::Some({p})'
def via(v, p, f, k):  # 実リンクをたどって payload を確かめる
    return rd(f'{v}_link', p, f) + f'''let {v}_seen = match {v}_link {{
    None => {{ u8(0) }},
    Some(q) => {{ loan_read(life) {{ |s| let r = ref_from_ptr(read, q, s); read(r@payload) }} }},
}};
assert({v}_seen == u8({k}));
'''
def arm(link, body): return f'match {link} {{\n    None => {{ unit }},\n    Some(q) => {{\n{body}unit\n}},\n}};\n'
def ins_inline(t, e, p):
    if p is None: return wr(f'{t}1', e, 'prev', O+'::None') + wr(f'{t}2', e, 'next', O+'::None')
    return (rd(f'{t}n', p, 'next') + wr(f'{t}1', e, 'next', f'{t}n') + wr(f'{t}2', e, 'prev', some(p)) + wr(f'{t}3', p, 'next', some(e))
            + rd(f'{t}m', e, 'next') + arm(f'{t}m', wr(f'{t}4', 'q', 'prev', some(e))))
def rem_inline(t, e, half=False):
    s = rd(f'{t}n', e, 'next') + rd(f'{t}p', e, 'prev')
    if not half: s += arm(f'{t}n', wr(f'{t}1', 'q', 'prev', f'{t}p'))
    return s + arm(f'{t}p', wr(f'{t}2', 'q', 'next', f'{t}n'))
FN = f'''fn insque(e: ptr<Node>, pred: {O}, s: ref<read,LifetimeDomain>) -> unit {{
    match pred {{
        None => {{
            let w = ref_from_ptr(write, e, s);
            let o1 = replace(w@prev, {O}::None);
            let o2 = replace(w@next, {O}::None);
            unit
        }},
        Some(p) => {{
            let wp = ref_from_ptr(write, p, s);
            let we = ref_from_ptr(write, e, s);
            let o1 = replace(we@next, read(wp@next));
            let o2 = replace(we@prev, {O}::Some(p));
            let o3 = replace(wp@next, {O}::Some(e));
            match read(we@next) {{
                None => {{ unit }},
                Some(n) => {{
                    let wn = ref_from_ptr(write, n, s);
                    let o4 = replace(wn@prev, {O}::Some(e));
                    unit
                }},
            }}
        }},
    }}
}}

fn remque(e: ptr<Node>, s: ref<read,LifetimeDomain>) -> unit {{
    let r = ref_from_ptr(read, e, s);
    let next = read(r@next);
    let prev = read(r@prev);
    match next {{
        None => {{ unit }},
        Some(n) => {{
            let wn = ref_from_ptr(write, n, s);
            let o1 = replace(wn@prev, prev);
            unit
        }},
    }};
    match prev {{
        None => {{ unit }},
        Some(p) => {{
            let wp = ref_from_ptr(write, p, s);
            let o2 = replace(wp@next, next);
            unit
        }},
    }}
}}
'''
HF = f'''fn set_link(edge: ref<write,{O}>, value: {O}) -> {O} {{
    replace(edge, value)
}}
'''
def call(t, w): return f'let {t} = loan_read(life) {{ |s| {w} }};\n'
def rem_helper(t, e):  # 隣は呼出し側が求め、書込みだけを関数に渡す
    h = lambda v, f, x: f'let {v} = loan_read(life) {{ |s| let w = ref_from_ptr(write, q, s); set_link(w@{f}, {x}) }};\n'
    return (rd(f'{t}n', e, 'next') + rd(f'{t}p', e, 'prev') + arm(f'{t}n', h(f'{t}1', 'prev', f'{t}p')) + arm(f'{t}p', h(f'{t}2', 'next', f'{t}n')))
def program(kind='inline', bug=None):
    I = ins_inline; R = rem_inline; pre = ''
    if kind == 'fn':
        pre = FN
        I = lambda t, e, p: call(t, f'insque({e}, {some(p) if p else O+"::None"}, s)')
        R = lambda t, e, half=False: call(t, f'remque({e}, s)')
    if kind == 'helper':
        pre = HF; R = lambda t, e, half=False: rem_helper(t, e)
    body = I('i', 'a', None) + I('j', 'c', 'a') + I('k', 'b', 'a')
    body += via('ab', 'a', 'next', 2) + via('bc', 'b', 'next', 3) + via('cb', 'c', 'prev', 2) + via('ba', 'b', 'prev', 1)
    if bug != 'free_without_remove': body += R('r', 'b', bug == 'half_unlink')
    if bug != 'leak': body += end('b')
    if bug == 'double_free': body += 'let again = loan_exclusive_read(life) { |ending| destroy(b, ending) };\nlet full_again = erase_slot<Node>(again);\ndeallocate(allocation_b, full_again);\n'
    if bug == 'use_removed': body += rd('gone', 'b', 'payload') + 'assert(gone == u8(2));\n'
    body += via('ac', 'a', 'next', 3) + via('ca', 'c', 'prev', 1) + end('c') + end('a') + 'finalize_domain(life);\nunit\n'
    fail_c = end('b') + ('' if bug == 'leak_on_failure' else end('a')) + 'finalize_domain(life);\nunit\n'
    s = f'''struct Node {{ next: {O}, prev: {O}, spare: {O}, payload: u8 }}

{pre}
fn main() -> unit {{
match try_allocate_one<Node>() {{
None => {{ unit }},
Some(grant_a) => {{
let life = lifetime_domain();
{node('a', 1)}match try_allocate_one<Node>() {{
None => {{
{end('a')}finalize_domain(life);
unit
}},
Some(grant_b) => {{
{node('b', 2)}match try_allocate_one<Node>() {{
None => {{
{fail_c}}},
Some(grant_c) => {{
{node('c', 3)}{body}}},
}}
}},
}}
}},
}}
}}
'''
    d = 0; r = []
    for l in s.split('\n'):
        l = l.strip(); lead = len(l) - len(l.lstrip('})'))
        r.append(('    ' * max(d - (1 if lead else 0), 0) + l) if l else '')
        d += l.count('{') - l.count('}')
    return '\n'.join(r)
variants = {'t2_fn': dict(kind='fn'), 't2_inline': {}, 't2_helper': dict(kind='helper')}
variants |= {f't2_inline_{b}': dict(bug=b) for b in ('leak', 'double_free', 'free_without_remove', 'use_removed', 'leak_on_failure', 'half_unlink')}
for n, k in variants.items(): (out / f'{n}.nl').write_text(program(**k))
