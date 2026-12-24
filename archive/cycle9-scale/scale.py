#!/usr/bin/env python3
"""How large may an ordinary program be before CHECK refuses it, and how fast does CHECK slow down?

  scale.py NEWLANGC OUT.tsv [--only NAME[,NAME]] [--cap N] [--slow MS] [--native GCC]
  scale.py --write DIR N[,N...]              write the inputs only

One axis is changed at a time; everything else in the program stays the same. Every input is valid by construction,
and a twin with one mistake (bad) exists where the axis is about links, so that a repair cannot win by forgetting a link.

  if/*       n ifs in one function
  call/*     n calls in one function
  element/*  an array of n elements
  held/*     n choices whose effect is still visible at the same time

Pairs to read together:
  call/closed    the callee makes, links and frees everything itself: nothing is left to tell apart afterwards
  call/left      the callee links two nodes of the caller or not; the link is still there when it returns, and the
                 caller undoes it without asking: here the difference between the two arms must be kept
  call/linked    the same link is set again or left alone; one unconditional store of None ends it (no arm to remember)
  call/no-choice, call/value-choice    call/closed with no choice, or with a choice that changes a number only

For each axis the tool finds the first refused n (doubling, then one by one from the last accepted n) and the CHECK time.
The number of paths CHECK keeps cannot be seen from outside: it is always reported as unknown.
"""
import os
import re
import subprocess
import sys
import tempfile
import time

LINK = '''struct Node { next: Option<ptr<Node>>, prev: Option<ptr<Node>>, key: u8 }
fn insert_after(node: ptr<Node>, place: ptr<Node>, s: ref<read,LifetimeDomain>) -> unit {
  let w = ref_from_ptr(write, node, s);
  let p = ref_from_ptr(write, place, s);
  let after = read(p@next);
  store(w@next, after);
  store(w@prev, Option<ptr<Node>>::Some(place));
  store(p@next, Option<ptr<Node>>::Some(node));
  match after { None => { unit }, Some(m) => { let q = ref_from_ptr(write, m, s); store(q@prev, Option<ptr<Node>>::Some(node)) }, }
}
fn remove(node: ptr<Node>, s: ref<read,LifetimeDomain>) -> unit {
  let r = ref_from_ptr(read, node, s);
  let after = read(r@next);
  let before = read(r@prev);
  match after { None => { unit }, Some(m) => { let q = ref_from_ptr(write, m, s); store(q@prev, before) }, };
  match before { None => { unit }, Some(m) => { let q = ref_from_ptr(write, m, s); store(q@next, after) }, }
}
fn next_key(node: ptr<Node>, s: ref<read,LifetimeDomain>) -> u8 {
  let r = ref_from_ptr(read, node, s);
  match read(r@next) { None => { u8(0) }, Some(m) => { let q = ref_from_ptr(read, m, s); read(q@key) }, }
}
fn set_next(node: ptr<Node>, to: Option<ptr<Node>>, s: ref<read,LifetimeDomain>) -> unit {
  let w = ref_from_ptr(write, node, s);
  store(w@next, to)
}
fn set_key(node: ptr<Node>, to: u8, s: ref<read,LifetimeDomain>) -> unit { let w = ref_from_ptr(write, node, s); store(w@key, to) }
'''
COIN = '''fn coin() -> bool {
  match try_allocate_one<u8>() { None => { false }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); true }, }
}
'''
NONE, SOME = 'Option<ptr<Node>>::None', 'Option<ptr<Node>>::Some'


def node(name, key, inner):
    """allocate a node in Domain d, run inner, free the node; on failure do nothing"""
    return f'''match try_allocate_one<Node>() {{ None => {{ unit }}, Some(g) => {{
 let OneBacking {{ allocation, raw }} = g;
 let al_{name} = allocation;
 let sl_{name} = into_slot<Node>(raw);
 let {name} = loan_read(d) {{ |s| initialize(sl_{name}, Node {{ next: {NONE}, prev: {NONE}, key: u8({key % 200 + 1}) }}, s) }};
{inner} let e_{name} = loan_exclusive_read(d) {{ |s| destroy({name}, s) }};
 deallocate(al_{name}, erase_slot<Node>(e_{name}));
 unit }}, }};
'''


def loan(x):
    return f' loan_read(d) {{ |s| {x} }};\n'


def cond(c, x):
    return f' if ({c}) {{ loan_read(d) {{ |s| {x} }} }} else {{ unit }};\n'


def domain(body):
    return f' let d = lifetime_domain();\n {body} finalize_domain(d);\n'


SEE = lambda a: f' loan_read(d) {{ |s| let seen = next_key({a}, s); unit }};\n'


# ---- if
def if_value(n):
    return ('fn f(n: usize) -> usize {\n' + ''.join(f' let a{i} = if (n < usize({i + 1})) {{ usize(1) }} else {{ usize(2) }};\n' for i in range(n))
            + f' a{n - 1}\n}}\nfn main() -> unit {{ let x = f(usize(0)); assert(x == usize(1)); unit }}\n')


def if_unit(n):
    return ('fn f(n: usize) -> usize {\n' + ''.join(f' if (n == usize({i + 1})) {{ assert(n > usize(0)); unit }} else {{ unit }};\n' for i in range(n))
            + ' n\n}\nfn main() -> unit { let x = f(usize(1)); assert(x == usize(1)); unit }\n')


def if_return(n):
    return ('fn f(n: usize) -> usize {\n' + ''.join(f' if (n == usize({i + 1})) {{ return usize({i + 7}); }} else {{ unit }};\n' for i in range(n))
            + ' usize(0)\n}\nfn main() -> unit { let x = f(usize(1)); assert(x == usize(7)); unit }\n')


def if_link_undone(n):
    """one pair of nodes; a choice links them and an unconditional remove unlinks them, n times over"""
    fix = loan(f'let w = ref_from_ptr(write, b, s); store(w@next, {NONE}); store(w@prev, {NONE})')
    body = ''.join(cond(f'c{i}', 'insert_after(b, a, s)') + SEE('a') + loan('remove(b, s)') + fix for i in range(n))
    return LINK + COIN + ('fn run(' + ', '.join(f'c{i}: bool' for i in range(n)) + ') -> unit {\n' + domain(node('a', 1, node('b', 2, body) + SEE('a')))
                          + ' unit }\nfn main() -> unit { run(' + ', '.join(['coin()'] * n) + ') }\n')


# ---- call
def call_scalar(n):
    return ('fn g(n: usize) -> usize { if (n < usize(9)) { n + usize(1) } else { usize(0) } }\nfn main() -> unit {\n'
            + ''.join(f' let x{i} = g(usize(0));\n assert(x{i} == usize(1));\n' for i in range(n)) + ' unit }\n')


def closed(n, act, tail):
    body = act + SEE('a') + tail
    return LINK + COIN + ('fn round(c: bool) -> unit {\n' + domain(node('a', 1, node('b', 2, body) + SEE('a'))) + ' unit }\nfn main() -> unit {\n'
                          + ' round(coin());\n' * n + ' unit }\n')


def call_closed(n):
    return closed(n, cond('c', 'insert_after(b, a, s)'), loan('remove(b, s)'))


def call_closed_bad(n):
    return closed(n, cond('c', 'insert_after(b, a, s)'), '')


def call_no_choice(n):
    return closed(n, loan('insert_after(b, a, s)'), loan('remove(b, s)'))


def call_value_choice(n):
    return closed(n, loan('insert_after(b, a, s)') + cond('c', 'set_key(b, u8(9), s)'), loan('remove(b, s)'))


def linked(n, tail):
    """n calls; each links a to b or leaves the link of a alone, and the link outlives the call"""
    body = loan('maybe(a, b, coin(), s)') * n + SEE('a') + tail
    return LINK + COIN + (f'fn maybe(x: ptr<Node>, y: ptr<Node>, c: bool, s: ref<read,LifetimeDomain>) -> unit {{\n if (c) {{ set_next(x, {SOME}(y), s) }} else {{ unit }}\n}}\n'
                          + 'fn main() -> unit {\n' + domain(node('a', 1, node('b', 2, body) + SEE('a'))) + ' unit }\n')


def call_linked(n):
    return linked(n, loan(f'set_next(a, {NONE}, s)'))


def call_linked_bad(n):
    return linked(n, '')


def left(n, skip=False):
    """n times: the callee links b behind a or not and returns; the caller takes b out without asking which it was"""
    fix = loan(f'let w = ref_from_ptr(write, b, s); store(w@next, {NONE}); store(w@prev, {NONE})')
    one = loan('maybe(b, a, coin(), s)') + SEE('a')
    body = (one + loan('remove(b, s)') + fix) * (n - 1) + one + ('' if skip else loan('remove(b, s)'))
    return LINK + COIN + ('fn maybe(x: ptr<Node>, y: ptr<Node>, c: bool, s: ref<read,LifetimeDomain>) -> unit {\n if (c) { insert_after(x, y, s) } else { unit }\n}\n'
                          + 'fn main() -> unit {\n' + domain(node('a', 1, node('b', 2, body) + SEE('a'))) + ' unit }\n')


def call_left(n):
    return left(n)


def call_left_bad(n):
    return left(n, True)


# ---- element
def array(n):
    return f'Array<u8,{n}>{{' + ', '.join(f'u8({i % 2})' for i in range(n)) + '}'


def element_loop(n):
    return (f'fn ones(a: ref<read,Array<u8,{n}>>) -> usize {{\n let v = array_span(a);\n loop (i = usize(0), t = usize(0)) {{\n  if (i < len(v)) {{ let x = read(element(v, i));\n'
            f'   let one = x == u8(1);\n   if (one) {{ if (t < usize({n})) {{ continue(i + usize(1), t + usize(1)); }} else {{ break t; }} }} else {{ continue(i + usize(1), t); }} }} else {{ break t; }} }}\n}}\n'
            f'fn main() -> unit {{ let a = {array(n)}; let t = loan_read(a) {{ |r| ones(r) }}; assert(t == usize({n // 2})); unit }}\n')


def element_read(n):
    return (f'fn at(a: ref<read,Array<u8,{n}>>, i: usize) -> u8 {{ if (i < usize({n})) {{ read(element(array_span(a), i)) }} else {{ u8(7) }} }}\n'
            f'fn main() -> unit {{ let a = {array(n)};\n let x = loan_read(a) {{ |r| at(r, usize({n - 1})) }};\n assert(x == u8({(n - 1) % 2}));\n let y = loan_read(a) {{ |r| at(r, usize({n})) }};\n assert(y == u8(7)); unit }}\n')


def element_read_bad(n):
    return element_read(n).replace(f'i < usize({n})', f'i <= usize({n})')


# ---- held
def held(n, skip=False):
    """n nodes, each put behind the head or not; all are held, then taken out one after another"""
    def build(i):
        if i == n:
            return ''.join(cond(f'c{j}', f'insert_after(n{j}, head, s)') for j in range(n)) + SEE('head')
        return node(f'n{i}', i + 2, build(i + 1) + ('' if skip and i == 0 else loan(f'remove(n{i}, s)')))
    return LINK + COIN + ('fn run(' + ', '.join(f'c{i}: bool' for i in range(n)) + ') -> unit {\n' + domain(node('head', 1, build(0) + SEE('head')))
                          + ' unit }\nfn main() -> unit { run(' + ', '.join(['coin()'] * n) + ') }\n')


def held_insert(n):
    return held(n)


def held_insert_bad(n):
    return held(n, True)


def held_pairs(n, skip=False):
    """n separate pairs, each linked or not; no pair can reach another"""
    def build(i):
        if i == n:
            return ''.join(cond(f'c{j}', f'set_next(a{j}, {SOME}(b{j}), s)') for j in range(n)) + ''.join(SEE(f'a{j}') for j in range(n))
        cut = '' if skip and i == 0 else loan(f'set_next(a{i}, {NONE}, s)')
        return node(f'a{i}', 2 * i + 1, node(f'b{i}', 2 * i + 2, build(i + 1) + cut) + SEE(f'a{i}'))
    return LINK + COIN + ('fn run(' + ', '.join(f'c{i}: bool' for i in range(n)) + ') -> unit {\n' + domain(build(0))
                          + ' unit }\nfn main() -> unit { run(' + ', '.join(['coin()'] * n) + ') }\n')


def held_pairs_bad(n):
    return held_pairs(n, True)


def held_values(n):
    """n chosen numbers, all used at the end: the control without links"""
    s = ''.join(f' let v{i} = if (c{i}) {{ u8(1) }} else {{ u8(2) }};\n' for i in range(n)) + ''.join(f' assert(v{i} > u8(0));\n' for i in range(n))
    return COIN + 'fn run(' + ', '.join(f'c{i}: bool' for i in range(n)) + f') -> unit {{\n{s} unit }}\nfn main() -> unit {{ run(' + ', '.join(['coin()'] * n) + ') }\n'


AXES = {
    'if/value': (if_value, None), 'if/unit': (if_unit, None), 'if/return': (if_return, None), 'if/link-undone': (if_link_undone, None),
    'call/scalar': (call_scalar, None), 'call/closed': (call_closed, call_closed_bad), 'call/no-choice': (call_no_choice, None),
    'call/value-choice': (call_value_choice, None), 'call/left': (call_left, call_left_bad),
    'call/linked': (call_linked, call_linked_bad),
    'element/loop': (element_loop, None), 'element/read': (element_read, element_read_bad),
    'held/insert': (held_insert, held_insert_bad), 'held/pairs': (held_pairs, held_pairs_bad), 'held/values': (held_values, None),
}


def check(nlc, src, times=1):
    """-> (accepted, class[code] or '', ms: the smallest of `times` runs)"""
    with tempfile.TemporaryDirectory() as d:
        open(d + '/p.nl', 'w').write(src)
        best = None
        for _ in range(times):
            t = time.perf_counter()
            try:
                q = subprocess.run([nlc, '--check', d + '/p.nl'], capture_output=True, text=True, timeout=60)
            except subprocess.TimeoutExpired:
                return False, 'timeout', 60000.0
            ms = (time.perf_counter() - t) * 1000
            best = ms if best is None else min(best, ms)
        m = re.search(r'error\((\w+)\)\[([^\]]+)\]', q.stderr)
        return q.returncode == 0, '' if q.returncode == 0 else f'{m[1]}[{m[2]}]' if m else f'exit {q.returncode}', best


def native(nlc, src, gcc):
    """run an accepted input with -O2 and with ASan/UBSan; -> 'ok' or what went wrong"""
    with tempfile.TemporaryDirectory() as d:
        open(d + '/p.nl', 'w').write(src)
        q = subprocess.run([nlc, d + '/p.nl'], capture_output=True, text=True)
        if q.returncode:
            return 'no C17'
        open(d + '/p.c', 'w').write(q.stdout)
        for opt in (['-O2'], ['-O1', '-fsanitize=address,undefined', '-fno-sanitize-recover=all']):
            if subprocess.run([gcc, '-std=c17', *opt, d + '/p.c', '-o', d + '/x'], capture_output=True).returncode:
                return 'gcc refused'
            if subprocess.run([d + '/x'], capture_output=True).returncode:
                return opt[-1] + ' failed'
        return 'ok'


def measure(nlc, name, cap, slow, gcc, out):
    make, bad = AXES[name]
    rows = {}

    def at(n, times=1):
        s = make(n)
        ok, code, ms = check(nlc, s, times)
        if n in rows:
            ms = min(ms, rows[n][2])
        rows[n] = (ok, code, ms, len(s))
        return ok, ms

    n, last, stop = 1, 0, ''
    while True:
        ok, ms = at(n)
        if not ok:
            break
        last = n
        if n >= cap or ms > slow:
            stop = 'cap' if n >= cap else 'slow'
            break
        n = min(2 * n, cap)
    if not ok:
        for k in range(last + 1, n):
            if not at(k)[0]:
                break
            last = k
    first = min((k for k in rows if not rows[k][0]), default=None)
    for k in [k for k in rows if rows[k][2] < 1000]:
        at(k, 2)  # smallest of three runs
    twin = ''
    if bad:  # the mistake must be refused at every size that was tried
        acc = [k for k in rows if check(nlc, bad(k))[0]]
        twin = f'ACCEPTED at {acc}' if acc else f'refused at all {len(rows)}'
    run = native(nlc, make(last), gcc) if gcc and last else ''
    for k in sorted(rows):
        ok, code, ms, size = rows[k]
        print(name, k, size, 'accept' if ok else 'refuse', code, f'{ms:.1f}', 'unknown', sep='\t', file=out)
    good = sorted(k for k in rows if rows[k][0])
    # growth of the time over the last doubling that was accepted
    half = max((k for k in good if 2 * k <= last), default=None)
    grow = f'x{rows[last][2] / rows[half][2]:.1f} from {half} to {last}' if half else ''
    a = f'{first} ({rows[first][3]:,} chars)' if first else f'none up to {last} ({rows[last][3]:,} chars{", stopped: slow" if stop == "slow" else ""})'
    t = f'{rows[last][2]:.0f}' if last else ''
    print(f'| {name} | {a} | {rows[first][1] if first else ""} | {last} | {t} | {grow} | {twin} | {run} |', flush=True)


def main():
    a = sys.argv[1:]
    if a[0] == '--write':
        os.makedirs(a[1], exist_ok=True)
        for name, (make, bad) in AXES.items():
            for n in map(int, a[2].split(',')):
                open(f'{a[1]}/{name.replace("/", "-")}-{n:03}.nl', 'w').write(make(n))
                if bad:
                    open(f'{a[1]}/{name.replace("/", "-")}-{n:03}-bad.nl', 'w').write(bad(n))
        return
    opt = lambda k, d: a[a.index(k) + 1] if k in a else d
    only = opt('--only', '')
    names = [n for n in AXES if not only or any(n.startswith(o) for o in only.split(','))]
    print('| axis | first refused n | diagnostic | largest accepted n | CHECK ms there | CHECK time growth | twin with a mistake | native there |')
    print('| --- | --- | --- | ---: | ---: | --- | --- | --- |')
    with open(a[1], 'w') as out:
        print('axis', 'n', 'chars', 'result', 'diagnostic', 'check_ms', 'paths_kept', sep='\t', file=out)
        for name in names:
            measure(a[0], name, int(opt('--cap', '256')), float(opt('--slow', '3000')), opt('--native', ''), out)


if __name__ == '__main__':
    main()
