#!/usr/bin/env python3
"""other_owner.py NEWLANGC …: the arms give DIFFERENT owners and end the other one (PR 2575 accepts some of these; no line of the PR says so).

Every row: the program, and whether it is right. Right ones run under ASan and UBSan for c true and false. Wrong ones must be refused."""
import re
import subprocess
import sys
import tempfile
H = 'struct Cell { v: u8 }\nstruct Own { p: ptr<Cell>, a: Allocation, d: LifetimeDomain }\n'
MAKE = 'fn make(g: OneBacking, v: u8) -> Own { let OneBacking { allocation, raw } = g; let e = into_slot<Cell>(raw); let d = lifetime_domain(); let p = loan_read(d) { |s| initialize(e, Cell { v: v }, s) }; Own { p: p, a: allocation, d: d } }\n'
END = 'fn end(o: Own) -> unit { let Own { p, a, d } = o; let e = loan_exclusive_read(d) { |z| destroy(p, z) }; let r = erase_slot<Cell>(e); finalize_domain(d); deallocate(a, r) }\n'
end = lambda o, n: f'let Own {{ p: p{n}, a: a{n}, d: d{n} }} = {o}; let e{n} = loan_exclusive_read(d{n}) {{ |z| destroy(p{n}, z) }}; let r{n} = erase_slot<Cell>(e{n}); finalize_domain(d{n}); deallocate(a{n}, r{n});'
make = lambda g, v, o, n: f'let OneBacking {{ allocation: a{n}, raw: r{n} }} = {g}; let e{n} = into_slot<Cell>(r{n}); let d{n} = lifetime_domain(); let p{n} = loan_read(d{n}) {{ |s| initialize(e{n}, Cell {{ v: {v} }}, s) }}; let {o} = Own {{ p: p{n}, a: a{n}, d: d{n} }};'
TWO = lambda body: H + 'fn go(c: bool, n: u8) -> u8 { match try_allocate_one<Cell>() { None => { n }, Some(g1) => { match try_allocate_one<Cell>() { None => { let OneBacking { allocation, raw } = g1; deallocate(allocation, raw); n }, Some(g2) => { ' + body + ' }, } }, } }\n'
DOM = lambda body: H + 'fn go(c: bool, n: u8) -> u8 { let a = lifetime_domain(); let b = lifetime_domain(); ' + body + ' }\n'
PICK = 'let d = if (c) { finalize_domain(b); a } else { finalize_domain(a); b };'
BOTH = make('g1', 'u8(1)', 'x', 1) + make('g2', 'u8(200)', 'y', 2)
CHOOSE = 'let o = if (c) { ' + end('y', 3) + ' x } else { ' + end('x', 3) + ' y };'
READ = 'let Own { p: p5, a: a5, d: d5 } = o; let v = loan_read(d5) { |s| let r = ref_from_ptr(read, p5, s); read(r@v) }; let e5 = loan_exclusive_read(d5) { |z| destroy(p5, z) }; let r5 = erase_slot<Cell>(e5); finalize_domain(d5); deallocate(a5, r5);'
ROWS = [
    ('domains: one is chosen, the other ended', True, DOM(PICK + ' finalize_domain(d); n')),
    ('domains: the other one is not ended', False, DOM('let d = if (c) { finalize_domain(b); a } else { b }; finalize_domain(d); n')),
    ('domains: the chosen one is not ended', False, DOM(PICK + ' n')),
    ('domains: an old name is ended too', False, DOM(PICK + ' finalize_domain(d); finalize_domain(a); n')),
    ('domains: the chosen one ended in its arm', False, DOM('let d = if (c) { finalize_domain(a); a } else { finalize_domain(a); b }; finalize_domain(d); finalize_domain(b); n')),
    ('domains: a root is made in the chosen one', True, TWO('let OneBacking { allocation: a2, raw: r2 } = g2; deallocate(a2, r2); let a = lifetime_domain(); let b = lifetime_domain(); ' + PICK + ' let OneBacking { allocation, raw } = g1; let e = into_slot<Cell>(raw); let p = loan_read(d) { |s| initialize(e, Cell { v: n }, s) }; let v = loan_read(d) { |s| let r = ref_from_ptr(read, p, s); read(r@v) }; let e2 = loan_exclusive_read(d) { |z| destroy(p, z) }; let w = erase_slot<Cell>(e2); finalize_domain(d); deallocate(allocation, w); v')),
    ('domains: ended while its root lives', False, TWO('let OneBacking { allocation: a2, raw: r2 } = g2; deallocate(a2, r2); let a = lifetime_domain(); let b = lifetime_domain(); ' + PICK + ' let OneBacking { allocation, raw } = g1; let e = into_slot<Cell>(raw); let p = loan_read(d) { |s| initialize(e, Cell { v: n }, s) }; finalize_domain(d); n')),
    ('domains: a live root under a, b chosen in one arm', False, TWO('let OneBacking { allocation: a2, raw: r2 } = g2; deallocate(a2, r2); let a = lifetime_domain(); let b = lifetime_domain(); let OneBacking { allocation, raw } = g1; let e = into_slot<Cell>(raw); let p = loan_read(a) { |s| initialize(e, Cell { v: n }, s) }; ' + PICK + ' let e2 = loan_exclusive_read(d) { |z| destroy(p, z) }; let w = erase_slot<Cell>(e2); finalize_domain(d); deallocate(allocation, w); n')),
    ('structs with live roots: one chosen, the other ended', True, TWO(BOTH + CHOOSE + end('o', 5) + ' n')),
    ('structs: the content is read, no fact used', True, TWO(BOTH + CHOOSE + READ + ' if (v == u8(1) || v == u8(200)) { n } else { u8(99) }')),
    ('structs: the content of x is assumed', False, TWO(BOTH + CHOOSE + READ + ' let w = v + u8(100); n')),
    ('structs: the old pointer of x is read', False, TWO(BOTH + CHOOSE + 'let Own { p: p5, a: a5, d: d5 } = o; let v = loan_read(d5) { |s| let r = ref_from_ptr(read, p1, s); read(r@v) }; let e5 = loan_exclusive_read(d5) { |z| destroy(p5, z) }; let r5 = erase_slot<Cell>(e5); finalize_domain(d5); deallocate(a5, r5); n')),
    ('structs: the old pointer of x is ended', False, TWO(BOTH + CHOOSE + 'let Own { p: p5, a: a5, d: d5 } = o; let e5 = loan_exclusive_read(d5) { |z| destroy(p1, z) }; let r5 = erase_slot<Cell>(e5); finalize_domain(d5); deallocate(a5, r5); n')),
    ('structs: the other one is not ended', False, TWO(BOTH + 'let o = if (c) { ' + end('y', 3) + ' x } else { y };' + end('o', 5) + ' n')),
    ('allocations crossed: a of x with the storage of y', False, TWO('let OneBacking { allocation: a1, raw: r1 } = g1; let OneBacking { allocation: a2, raw: r2 } = g2; let a = if (c) { deallocate(a2, r2); a1 } else { deallocate(a1, r1); a2 }; let r = if (c) { r2 } else { r1 }; deallocate(a, r); n')),
    ('allocations: both kept, given back in the other order', False, TWO('let OneBacking { allocation: a1, raw: r1 } = g1; let OneBacking { allocation: a2, raw: r2 } = g2; let a = if (c) { a1 } else { a2 }; deallocate(a, r1); n')),
    ('the storage of one, chosen, given back with a1', False, TWO('let OneBacking { allocation: a1, raw: r1 } = g1; let OneBacking { allocation: a2, raw: r2 } = g2; let r = if (c) { deallocate(a2, r2); r1 } else { deallocate(a2, r1); r2 }; deallocate(a1, r); n'))]
HELP = [(n + ' (by a function)', g, t.replace('fn go(', 'fn pick(a: LifetimeDomain, b: LifetimeDomain, c: bool) -> LifetimeDomain { if (c) { finalize_domain(b); a } else { finalize_domain(a); b } }\nfn go(').replace(PICK, 'let d = pick(a, b, c);')) for n, g, t in ROWS if PICK in t]
print('| program | should | ' + ' | '.join(x.split('/')[-1] for x in sys.argv[1:]) + ' |\n| --- | --- |' + ' --- |' * (len(sys.argv) - 1))
for name, good, t in ROWS + HELP:
    out = []
    for nl in sys.argv[1:]:
        with tempfile.TemporaryDirectory() as d:
            for called in (False, True):
                open(d + '/a.nl', 'w').write(t + 'fn main() -> unit { ' + ('let x = go(true, u8(3)); assert(x == u8(3)); let y = go(false, u8(4)); assert(y == u8(4)); ' if called else '') + 'unit }\n')
                q = subprocess.run([nl, d + '/a.nl'], capture_output=True, text=True); r = 'accepted' if not q.returncode else (re.search(r'\[([A-Z0-9-]+)\]', q.stderr) or ['', 'CRASH'])[1]
                if q.returncode or not good: break
            if good and not q.returncode:
                open(d + '/a.c', 'w').write(q.stdout); g = subprocess.run(['gcc-14', '-std=c17', '-Wall', '-Wextra', '-Wall', '-fsanitize=address,undefined', '-fno-sanitize-recover=all', d + '/a.c', '-o', d + '/a'], capture_output=True, text=True)
                x = subprocess.run([d + '/a'], capture_output=True, text=True) if not g.returncode else g; r += ', runs right' if not x.returncode and not x.stderr else ', NOT RIGHT'
            out.append(('**FALSE** ' if not good and r == 'accepted' else '') + r)
    print(f'| {name} | {"right" if good else "wrong"} | ' + ' | '.join(out) + ' |')
