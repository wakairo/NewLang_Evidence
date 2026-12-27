#!/usr/bin/env python3
"""same_owner.py NEWLANGC …: both arms of an if give back the same owner (#2476, PR 2575), without reading the change or its tests.

Eight owners, eight ways to write the arms, and the mistakes. right: run with c true and false under ASan and UBSan, the answer asserted.
wrong: must be refused from the definition alone."""
import collections
import os
import re
import subprocess
import sys
import tempfile
C = 'struct Counter { amount: u8 }\nstruct Owned { p: ptr<Counter>, allocation: Allocation, life: LifetimeDomain }\nstruct Buf { data: HeapArray<u8>, used: usize }\n'
START = 'let empty = into_slot<Counter>(raw); let life = lifetime_domain(); let p = loan_read(life) { |s| initialize(empty, Counter { amount: n }, s) };'
LOOK = 'let seen = loan_read(%s) { |s| let r = ref_from_ptr(read, %s, s); read(r@amount) };'
END = 'let gone = loan_exclusive_read(%s) { |e| destroy(%s, e) }; let whole = erase_slot<Counter>(gone); finalize_domain(%s); deallocate(%s, whole);'
one = lambda body: 'fn go(c: bool, n: u8) -> u8 { match try_allocate_one<Counter>() { None => { u8(0) }, Some(grant) => { ' + body + ' }, } }\n'
heap = lambda body: 'fn go(c: bool, n: u8) -> u8 { match try_heap_array<u8>(usize(4)) { None => { u8(0) }, Some(h) => { loan_write(h) { |w| store(element(array_span(w), usize(1)), n) }; ' + body + ' }, } }\n'
OPEN = 'let OneBacking { allocation, raw } = grant; '
# owner: (its name, its type, the program around `let o = <the if>;`, the release of o, the release of the first name again)
KIND = {
    'grant': ('grant', 'OneBacking', one, '', 'let OneBacking { allocation, raw } = %s; deallocate(allocation, raw);', 'n'),
    'Allocation': ('allocation', 'Allocation', one, OPEN, 'deallocate(%s, raw);', 'n'),
    'Storage': ('raw', 'Storage', one, OPEN, 'deallocate(allocation, %s);', 'n'),
    'slot': ('empty', 'Slot<Counter>', one, OPEN + 'let empty = into_slot<Counter>(raw);', 'let whole = erase_slot<Counter>(%s); deallocate(allocation, whole);', 'n'),
    'LifetimeDomain': ('life', 'LifetimeDomain', one, OPEN + START, LOOK % ('{0}', 'p') + END % ('{0}', 'p', '{0}', 'allocation'), 'seen'),
    'struct': ('x', 'Owned', one, OPEN + START + 'let x = Owned { p: p, allocation: allocation, life: life };', 'let Owned { p: q, allocation: a2, life: l2 } = %s; ' + (LOOK % ('l2', 'q') + END % ('l2', 'q', 'l2', 'a2')).replace('%', '%%'), 'seen'),
    'HeapArray': ('h', 'HeapArray<u8>', heap, '', 'let seen = loan_read({0}) {{ |r| let t = array_span(r); if (usize(1) < len(t)) {{ read(element(t, usize(1))) }} else {{ u8(0) }} }}; release_heap({0});', 'seen'),
    'struct with HeapArray': ('b', 'Buf', heap, 'let b = Buf { data: h, used: usize(2) };', 'let Buf { data, used } = %s; let seen = loan_read(data) { |r| let t = array_span(r); if (usize(1) < len(t)) { read(element(t, usize(1))) } else { u8(0) } }; release_heap(data);', 'seen')}


def end(kind, name):
    t = KIND[kind][4]
    if '{0}' in t and '%s' not in t: return t.replace('{0}', name).replace('{{', '{').replace('}}', '}')
    return t.replace('%s', name)


ARMS = {
    'as it is': lambda o, t: f'if (c) {{ {o} }} else {{ {o} }}',
    'another name in one arm': lambda o, t: f'if (c) {{ let k = {o}; k }} else {{ {o} }}',
    'if in if': lambda o, t: f'if (c) {{ if (n < u8(9)) {{ {o} }} else {{ {o} }} }} else {{ {o} }}',
    'a local is written': lambda o, t: f'if (c) {{ loan_write(z) {{ |w| store(w, u8(7)) }}; {o} }} else {{ {o} }}',
    'through a function': lambda o, t: f'if (c) {{ keep({o}) }} else {{ {o} }}',
    'a loop in an arm': lambda o, t: f'if (c) {{ let m = loop (i = u8(0)) {{ if (i < u8(3)) {{ continue(i + u8(1)); }} else {{ break i; }} }}; {o} }} else {{ {o} }}',
    'two times': lambda o, t: f'if (c) {{ {o} }} else {{ {o} }}; let o = if (n < u8(5)) {{ o1 }} else {{ o1 }}',
    'after a test of a local': lambda o, t: f'if (n > u8(3) && c) {{ {o} }} else {{ {o} }}'}


def fresh(t):  # the same text with other names for what it binds
    for w in ('seen', 'gone', 'whole', 'allocation:', 'a2', 'l2'): t = re.sub(rf'\b{w}\b' if w[-1] != ':' else r'allocation(?=, raw \})', w.rstrip(':') + ('0' if w[-1] != ':' else ': allocation0'), t)
    if 'raw } =' in t: t = t.replace('raw } =', 'raw: raw0 } =').replace('deallocate(allocation, raw)', 'deallocate(allocation0, raw0)')
    t = t.replace('p: q,', 'p: q0,').replace(', q, ', ', q0, ').replace('destroy(q,', 'destroy(q0,')
    return t.replace('{ data, used }', '{ data: data0, used: used0 }').replace('(data)', '(data0)')


def text(kind, arm, wrong=None):
    o, ty, wrap, before, _, answer = KIND[kind]; a = ARMS[arm](o, ty); x = end(kind, 'o'); own = f' {o} }}'
    let = 'o1' if arm == 'two times' else 'o'; after = ''
    if wrong == 'released in one arm too':  # the arm releases it and still gives its name back
        r = fresh(end(kind, o))
        a = a[::-1].replace(f'{{ {o} }}'[::-1], f'{{ {r} {o} }}'[::-1], 1)[::-1]
    if wrong == 'the old name is released too': after = fresh(end(kind, o))
    if wrong == 'not released': x = ('let seen = n;' if answer == 'seen' else '')
    if wrong == 'released two times': after = fresh(x)
    if wrong == 'one arm gives nothing back': a = a[::-1].replace(f'{{ {o} }}'[::-1], f'{{ {end(kind, o)} return u8(1); }}'[::-1], 1)[::-1]; x = ''; after = ''
    body = f'let z = u8(1); {before} let {let} = {a}; {x} {after} {answer}'
    if wrong == 'one arm gives nothing back' and answer == 'seen': body = body[:-4] + 'n'
    relay = f'fn keep(v: {ty}) -> {ty} {{ v }}\n' if 'keep(' in a else ''
    return C + relay + wrap(body)


WRONG = ['released in one arm too', 'the old name is released too', 'not released', 'released two times', 'one arm gives nothing back']
# The content changes in one arm; what was known before the if must not be used after it. The right twin tests the value again.
ADD = ('let m = seen + u8(100); m', 'let m = if (seen < u8(100)) { seen + u8(100) } else { seen }; m')


def stale(kind, right):
    o, ty, wrap, before, _, _ = KIND[kind]
    put = {'struct': 'loan_write(x@life)', 'LifetimeDomain': 'x'}.get(kind)
    w = ('loan_read(life) { |s| let r = ref_from_ptr(write, p, s); store(r@amount, u8(200)) };' if kind == 'LifetimeDomain' else
         'loan_write(h) { |r| store(element(array_span(r), usize(1)), u8(200)) };')
    b = f'if (n < u8(9)) {{ {before} let o = if (c) {{ {w} {o} }} else {{ {o} }}; {end(kind, "o")} {ADD[right]} }} else {{ '
    rest = {'LifetimeDomain': 'let OneBacking { allocation, raw } = grant; deallocate(allocation, raw); n }', 'HeapArray': 'release_heap(h); n }'}[kind]
    return C + wrap(b + rest)


def two(right):  # two backings; the arms give the same one, or different ones
    y = 'g1' if right else 'g2'
    return C + 'fn go(c: bool, n: u8) -> u8 { match try_allocate_one<Counter>() { None => { u8(0) }, Some(g1) => { match try_allocate_one<Counter>() { None => { let OneBacking { allocation, raw } = g1; deallocate(allocation, raw); u8(0) }, Some(g2) => { ' \
        f'let o = if (c) {{ g1 }} else {{ {y} }}; let OneBacking {{ allocation: a, raw: r }} = o; deallocate(a, r); let OneBacking {{ allocation: a2, raw: r2 }} = g2; deallocate(a2, r2); n }}, }} }}, }} }}\n'


def sets():
    for k in KIND:
        for a in ARMS:
            yield True, f'{k}, {a}', text(k, a), 'n'
            for w in WRONG: yield False, f'{k}, {a}, {w}', text(k, a, w), None
    for k in ('LifetimeDomain', 'HeapArray'): yield True, f'{k}, content changed, tested again', stale(k, 1), 'stale'; yield False, f'{k}, content changed, old value used', stale(k, 0), None
    yield True, 'HeapArray, its length after the if', text('HeapArray', 'as it is').replace('if (usize(1) < len(t)) { read(element(t, usize(1))) } else { u8(0) }', 'read(element(t, usize(1)))'), 'n'
    for right in (True, False):  # the arm gives back the Allocation and writes the root, which another owner keeps alive
        t = stale('LifetimeDomain', right).replace('; life } else { life }', '; allocation } else { allocation }').replace('(o)', '(life)').replace('deallocate(allocation, whole)', 'deallocate(o, whole)')
        yield right, f'Allocation, content changed, {"tested again" if right else "old value used"}', t, 'stale' if right else None
    yield True, 'two backings, the same one', two(True), 'n'; yield False, 'two backings, different ones', two(False), None


def main():
    P = list(sets())
    if sys.argv[1] == '--show': [print(n, '\n' + t) for r, n, t, _ in P if sys.argv[2] in n]; return
    for nl in sys.argv[1:]:
        S, runs, bad = collections.defaultdict(collections.Counter), collections.Counter(), []
        for right, name, t, answer in P:
            with tempfile.TemporaryDirectory() as d:
                f = d + '/a.nl'; ans = lambda c, n: (n if answer == 'n' else (200 if c else n + 100) if n < 9 else n)
                calls = ' '.join(f'let r{i} = go({str(c).lower()}, u8({n})); assert(r{i} == u8({ans(c, n)}));' for i, (c, n) in enumerate([(c, n) for c in (True, False) for n in (2, 6, 40)])) if right else ''
                open(f, 'w').write(t + f'fn main() -> unit {{ {calls} unit }}\n')
                q = subprocess.run([nl, f], capture_output=True, text=True); v = 'accepted' if not q.returncode else (re.search(r'\[([A-Z0-9-]+)\]', q.stderr) or ['', 'CRASH'])[1] + (' no C' if q.returncode == 4 else '')
                S[('right ' if right else 'wrong ') + (name.split(',')[0] if right else name.split(', ')[-1])][v] += 1
                if not right and v == 'accepted': bad.append(name)
                if right and v == 'accepted':
                    open(d + '/a.c', 'w').write(q.stdout)
                    g = subprocess.run(['gcc', '-std=c17', '-O1', '-Wall', '-Wextra', '-Werror', '-fsanitize=address,undefined', '-fno-sanitize-recover=all', d + '/a.c', '-o', d + '/a'], capture_output=True, text=True)
                    x = subprocess.run([d + '/a'], capture_output=True, text=True) if not g.returncode else g
                    runs['right' if not x.returncode and not x.stderr else f'NOT RIGHT: {name}: {x.stderr[:200]}'] += 1
        print(f'\n### {os.path.basename(nl)}\nruns: {dict(runs)}\nFALSE ACCEPTANCES: {bad}\n')
        for k in sorted(S): print(f'- {k}: ' + ', '.join(f'{v} {n}' for v, n in S[k].most_common()))


if __name__ == '__main__': main()
