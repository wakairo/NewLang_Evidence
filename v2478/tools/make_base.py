"""Pankの初期実装2つを書き出す。python3 -I make_base.py T2_FN OUT_DIR"""
import pathlib, sys
src, out = pathlib.Path(sys.argv[1]).read_text(), pathlib.Path(sys.argv[2])
N = 'Option<ptr<Node>>::None'
S = lambda p: f'Option<ptr<Node>>::Some({p})'
lib = src[:src.index('fn main()')]
struct = lib[:lib.index('fn insque')]
lib += '''fn evict(e: ptr<Node>, s: ref<read,LifetimeDomain>) -> u8 {
    remque(e, s);
    let r = ref_from_ptr(read, e, s);
    read(r@payload)
}

fn next_payload(e: ptr<Node>, s: ref<read,LifetimeDomain>) -> u8 {
    let r = ref_from_ptr(read, e, s);
    match read(r@next) {
        None => { u8(0) },
        Some(n) => { let q = ref_from_ptr(read, n, s); read(q@payload) },
    }
}

fn prev_payload(e: ptr<Node>, s: ref<read,LifetimeDomain>) -> u8 {
    let r = ref_from_ptr(read, e, s);
    match read(r@prev) {
        None => { u8(0) },
        Some(p) => { let q = ref_from_ptr(read, p, s); read(q@payload) },
    }
}

'''
def node(x, v):
    return f'''let OneBacking {{ allocation, raw }} = grant_{x};
let allocation_{x} = allocation;
let empty_{x} = into_slot<Node>(raw);
let {x} = loan_read(life) {{ |s|
    initialize(empty_{x}, Node {{ next: {N}, prev: {N}, payload: u8({v}) }}, s)
}};'''
def free(x):
    return f'''let vacant_{x} = loan_exclusive_read(life) {{ |ending| destroy({x}, ending) }};
let full_{x} = erase_slot<Node>(vacant_{x});
deallocate(allocation_{x}, full_{x});'''
def ind(t, n): return '\n'.join(' ' * n + l if l else l for l in t.split('\n'))
END = 'finalize_domain(life);\nunit'
def skeleton(body):
    inner = 'match try_allocate_one<Node>() {\n    None => {\n' + ind(free('b') + '\n' + free('a') + '\n' + END, 8) + '\n    },\n    Some(grant_c) => {\n' + ind(node('c', 3) + '\n' + body + '\n' + free('c') + '\n' + free('a') + '\n' + END, 8) + '\n    },\n}'
    mid = 'match try_allocate_one<Node>() {\n    None => {\n' + ind(free('a') + '\n' + END, 8) + '\n    },\n    Some(grant_b) => {\n' + ind(node('b', 2) + '\n' + inner, 8) + '\n    },\n}'
    return 'fn main() -> unit {\n    match try_allocate_one<Node>() {\n        None => { unit },\n        Some(grant_a) => {\n' + ind('let life = lifetime_domain();\n' + node('a', 1) + '\n' + mid, 12) + '\n        },\n    }\n}\n'
def chk(e, d, v): return f'let {e}_{d} = loan_read(life) {{ |s| {d}_payload({e}, s) }};\nassert({e}_{d} == u8({v}));'
def chk2(name, e, d, v): return chk(e, d, v).replace(f'{e}_{d}', name)
fn = '\n'.join([
    f'loan_read(life) {{ |s| insque(a, {N}, s) }};', f'loan_read(life) {{ |s| insque(c, {S("a")}, s) }};', f'loan_read(life) {{ |s| insque(b, {S("a")}, s) }};',
    chk2('ab', 'a', 'next', 2), chk2('bc', 'b', 'next', 3), chk2('cb', 'c', 'prev', 2), chk2('ba', 'b', 'prev', 1),
    'let seen = loan_read(life) { |s| evict(b, s) };', 'assert(seen == u8(2));', free('b'), chk2('ac', 'a', 'next', 3), chk2('ca', 'c', 'prev', 1)])
def ins(e, p): return f'''loan_read(life) {{ |s|
    let wp = ref_from_ptr(write, {p}, s);
    let we = ref_from_ptr(write, {e}, s);
    store(we@next, read(wp@next));
    store(we@prev, {S(p)});
    store(wp@next, {S(e)});
    match read(we@next) {{
        None => {{ unit }},
        Some(n) => {{ let wn = ref_from_ptr(write, n, s); store(wn@prev, {S(e)}) }},
    }}
}};'''
def dchk(name, e, d, v): return f'''let {name} = loan_read(life) {{ |s|
    let r = ref_from_ptr(read, {e}, s);
    match read(r@{d}) {{
        None => {{ u8(0) }},
        Some(q) => {{ let t = ref_from_ptr(read, q, s); read(t@payload) }},
    }}
}};
assert({name} == u8({v}));'''
unl = '''let seen = loan_read(life) { |s|
    let r = ref_from_ptr(read, b, s);
    let next = read(r@next);
    let prev = read(r@prev);
    match next {
        None => { unit },
        Some(n) => { let wn = ref_from_ptr(write, n, s); store(wn@prev, prev) },
    };
    match prev {
        None => { unit },
        Some(p) => { let wp = ref_from_ptr(write, p, s); store(wp@next, next) },
    };
    read(r@payload)
};'''
direct = '\n'.join([ins('c', 'a'), ins('b', 'a'), dchk('ab', 'a', 'next', 2), dchk('bc', 'b', 'next', 3), dchk('cb', 'c', 'prev', 2), dchk('ba', 'b', 'prev', 1),
    unl, 'assert(seen == u8(2));', free('b'), dchk('ac', 'a', 'next', 3), dchk('ca', 'c', 'prev', 1)])
(out / 'fn.nl').write_text(lib + skeleton(fn)); (out / 'direct.nl').write_text(struct + skeleton(direct))
