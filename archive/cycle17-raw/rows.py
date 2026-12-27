#!/usr/bin/env python3
"""rows.py NEWLANGC: the rows of the table of #2576, each with right programs (run in C, gcc sanitizers and -O3, value checked) and wrong ones (must be refused)."""
import os, re, subprocess, sys, tempfile
T = 'struct T { x: u8, y: u8, z: u8 }\n'
def fn(body, head='', sig='fn f(a: usize, b: usize, c: bool) -> u8', none='u8(0)'):
    return f'{T}{head}{sig} {{ match try_allocate_one<T>() {{ None => {{ {none} }}, Some(g) => {{ let OneBacking {{ allocation, raw }} = g; {body} }}, }} }}\n'
END = ' deallocate(allocation, raw); r'
W = lambda o, v: f'storage_write_byte(s, {o}, byte(u8({v})));'
def R(o): return f'let q = storage_read_byte(s, {o}); u8(q)'
L = lambda b: 'let r = loan_read(raw) { |s| ' + b + ' };'
G = 'if (a < usize(3)) { unit } else { deallocate(allocation, raw); return u8(0); }; '
INIT = 'let e = into_slot<T>(raw); let d = lifetime_domain(); let p = loan_read(d) { |w| initialize(e, T { x: u8(5), y: u8(6), z: u8(7) }, w) }; '
FIN = 'let e2 = loan_exclusive_read(d) { |w| destroy(p, w) }; finalize_domain(d); '
u = lambda n: f'usize({n})'
ROWS = [  # row, right: [(program, a, b, c, value)], wrong: [program]
 ('storage_len', [(fn(L('let n = storage_len(s); if (n == usize(3)) { u8(1) } else { u8(2) }') + END), 0, 0, 0, 1),
                  (fn(L('let n = storage_len(s); if (a < n) { ' + W('a', 9) + R('a') + ' } else { u8(8) }') + END), 2, 0, 0, 9),
                  (fn(L('let n = storage_len(s); if (a < n) { ' + W('a', 9) + R('a') + ' } else { u8(8) }') + END), 3, 0, 0, 8)],
                 [fn('let n = storage_len(raw); deallocate(allocation, raw); u8(0)'), fn(L('let n = storage_len(s); if (a <= n) { ' + W('a', 9) + R('a') + ' } else { u8(8) }') + END)]),
 ('range of a byte', [(fn(G + L(W('a', 7) + R('a')) + END), 2, 0, 0, 7)],
  [fn(L(W('a', 7) + R('a')) + END), fn(L(W(u(3), 7) + 'u8(0)') + END), fn(G.replace('a <', 'a <=') + L(W('a', 7) + 'u8(0)') + END), fn(L(W(u(0), 1) + W(u(1), 1) + W(u(2), 1) + R('a')) + END)]),
 ('range of a copy', [(fn(L(W(u(0), 4) + W(u(1), 5) + 'copy_raw_bytes(s, usize(1), s, usize(0), usize(2)); ' + R(u(2))) + END), 0, 0, 0, 5),
                      (fn(L(W(u(0), 4) + W(u(1), 5) + W(u(2), 6) + 'copy_raw_bytes(s, usize(0), s, usize(1), usize(2)); ' + R(u(1))) + END), 0, 0, 0, 6),
                      (fn(L(W(u(1), 4) + 'copy_raw_bytes(s, usize(3), s, usize(0), usize(0)); ' + R(u(1))) + END), 0, 0, 0, 4)],
  [fn(L('copy_raw_bytes(s, usize(1), s, usize(0), usize(3)); u8(0)') + END), fn(L('copy_raw_bytes(s, usize(0), s, usize(1), usize(3)); u8(0)') + END),
   fn(L('copy_raw_bytes(s, usize(4), s, usize(0), usize(0)); u8(0)') + END), fn(L('copy_raw_bytes(s, usize(0), s, usize(4), usize(0)); u8(0)') + END),
   fn(G + L('copy_raw_bytes(s, a, s, usize(0), usize(2)); u8(0)') + END), fn(G + L('copy_raw_bytes(s, usize(0), s, a, usize(2)); u8(0)') + END),
   fn(L('copy_raw_bytes(s, usize(0), s, usize(18446744073709551615), usize(2)); u8(0)') + END)]),
 ('a copy keeps what is not written', [(fn(L(W(u(0), 4) + 'copy_raw_bytes(s, usize(0), s, usize(0), usize(3)); ' + R(u(0))) + END), 0, 0, 0, 4)],
  [fn(L(W(u(0), 4) + 'copy_raw_bytes(s, usize(0), s, usize(1), usize(1)); ' + R(u(0))) + END), fn(L(W(u(0), 4) + 'copy_raw_bytes(s, usize(1), s, usize(0), usize(2)); ' + R(u(2))) + END),
   fn(G + L(W(u(0), 4) + W(u(1), 4) + 'copy_raw_bytes(s, a, s, usize(2), usize(1)); ' + R(u(0))) + END)]),
 ('written on every path', [(fn(L('if (c) { ' + W(u(0), 1) + 'unit } else { ' + W(u(0), 2) + 'unit }; ' + R(u(0))) + END), 0, 0, 0, 2)],
  [fn(L(R(u(0))) + END), fn(L('if (c) { ' + W(u(0), 1) + 'unit } else { unit }; ' + R(u(0))) + END), fn(L('if (c) { ' + W(u(0), 1) + 'unit } else { ' + W(u(1), 1) + 'unit }; ' + R(u(0))) + END),
   fn(G + L(W('a', 1) + R(u(0))) + END), fn(L('let z = loop (i = usize(0)) { if (i < a) { ' + W(u(0), 1) + 'continue(i + usize(1)); } else { break i; } }; ' + R(u(0))) + END)]),
 ('a remembered offset', [(fn(G + L(W('a', 3) + 'let k = a; ' + R('k')) + END), 1, 0, 0, 3), (fn(G + L(W('a', 3) + 'if (a == b) { ' + R('b') + ' } else { u8(1) }') + END), 1, 1, 0, 3)],
  [fn(G + L(W('a', 3) + 'if (b < usize(3)) { ' + R('b') + ' } else { u8(1) }') + END), fn(G + L(W('a', 3) + 'if (c && b < usize(3)) { copy_raw_bytes(s, b, s, usize(0), usize(1)); unit } else { unit }; ' + R('a')) + END),
   fn(G + L('let k = if (c) { a } else { usize(0) }; if (c) { ' + W('a', 3) + 'unit } else { unit }; ' + R('k')) + END),
   fn(L('let z = loop (i = usize(0)) { if (i < usize(2)) { ' + W('i', 3) + 'let j = i + usize(1); ' + 'let q = storage_read_byte(s, j); continue(i + usize(1)); } else { break i; } }; u8(0)') + END)]),
 ('two storages', [], [fn('let r = match try_allocate_one<T>() { None => { u8(0) }, Some(h) => { let OneBacking { allocation: al, raw: ra } = h; let r = loan_read(raw) { |s| loan_read(ra) { |t| ' + W(u(0), 3) + 'let q = storage_read_byte(t, usize(0)); u8(q) } }; deallocate(al, ra); r }, };' + END),
   fn('let r = match try_allocate_one<T>() { None => { u8(0) }, Some(h) => { let OneBacking { allocation: al, raw: ra } = h; deallocate(allocation, ra); deallocate(al, raw); u8(0) }, }; r')]),
 ('lifetime', [(fn('loan_read(raw) { |s| ' + W(u(0), 3) + 'unit }; ' + L(R(u(0))) + END), 0, 0, 0, 3)],
  [fn('let r = loan_read(raw) { |s| deallocate(allocation, raw); u8(0) }; r'), fn('deallocate(allocation, raw); let r = loan_read(raw) { |s| u8(0) }; r'), fn('let k = loan_read(raw) { |s| s }; deallocate(allocation, raw); u8(0)'),
   fn('let r = loan_read(raw) { |s| let e = into_slot<T>(raw); let raw2 = erase_slot<T>(e); deallocate(allocation, raw2); u8(0) }; r')]),
 ('the bytes and a typed value', [(fn('loan_read(raw) { |s| ' + W(u(0), 3) + 'unit }; let e = into_slot<T>(raw); let w = erase_slot<T>(e); let r = loan_read(w) { |s| ' + R(u(0)) + ' }; deallocate(allocation, w); r'), 0, 0, 0, 3),
    (fn('loan_read(raw) { |s| ' + W(u(0), 3) + 'unit }; ' + INIT + 'let r = loan_read(d) { |w| let k = ref_from_ptr(read, p, w); let o = read(k); o@y }; ' + FIN + 'let w2 = erase_slot<T>(e2); deallocate(allocation, w2); r'), 0, 0, 0, 6)],
  [fn('loan_read(raw) { |s| ' + W(u(0), 3) + 'unit }; ' + INIT + FIN + 'let w = erase_slot<T>(e2); let r = loan_read(w) { |s| ' + R(u(0)) + ' }; deallocate(allocation, w); r'),
   fn('loan_read(raw) { |s| ' + W(u(0), 3) + W(u(1), 3) + W(u(2), 3) + 'unit }; let e = into_slot<T>(raw); let d = lifetime_domain(); let p = loan_exclusive_read(d) { |w| destroy(e, w) }; finalize_domain(d); deallocate(allocation, erase_slot<T>(p)); u8(0)'),
   fn(INIT + 'let r = loan_read(raw) { |s| ' + W(u(0), 3) + 'u8(0) }; ' + FIN + 'let w = erase_slot<T>(e2); deallocate(allocation, w); r'),
   fn(INIT + FIN + 'let w = erase_slot<T>(e2); let r = loan_read(w) { |s| ' + W(u(0), 3) + W(u(1), 3) + W(u(2), 3) + 'u8(0) }; let d2 = lifetime_domain(); let q = loan_read(d2) { |x| let k = ref_from_ptr(read, p, x); let o = read(k); o@y }; finalize_domain(d2); deallocate(allocation, w); q')]),
 ('names and types', [(fn(L('let n = storage_len(s); n') + END, 'fn storage_len(x: ref<read, u8>) -> u8 { read(x) }\n').replace('loan_read(raw) { |s|', 'let x = u8(4); loan_read(x) { |s|').replace('let r = let x = u8(4);', 'let x = u8(4); let r ='), 0, 0, 0, 4)],
  [fn('let r = loan_write(raw) { |s| u8(0) };' + END), fn(L('storage_write_byte(s, usize(0), u8(1)); u8(0)') + END), fn(L(W(u(0), 1) + 'let q = unchecked storage_read_byte(s, usize(0)); u8(q)') + END), fn(L('let q = storage_read_byte(s, usize(0)); u8(q)').replace('raw)', 'allocation)') + END),
   fn(L('storage_write_byte(s, u8(0), byte(u8(1))); u8(0)') + END), fn(L('copy_raw_bytes(s, usize(0), s, usize(0)); u8(0)') + END)]),
]
def check(s):
    q = subprocess.run([sys.argv[1], '--check', '/dev/stdin'], input=s, capture_output=True, text=True); m = re.search(r'\[([A-Z0-9-]+)\]', q.stderr)
    return 'ok' if not q.returncode else m[1] if m else str(q.returncode)
def native(s, a, b, c, v):
    r = []
    with tempfile.TemporaryDirectory() as d:
        open(d + '/a.nl', 'w').write(s + f'fn main() -> unit {{ let k = f(usize({a}), usize({b}), {"true" if c else "false"}); assert(k == u8({v})); unit }}\n')
        q = subprocess.run([sys.argv[1], d + '/a.nl'], capture_output=True, text=True)
        if q.returncode: return 'no C ' + q.stderr[:120]
        open(d + '/a.c', 'w').write(q.stdout)
        for cc in (['gcc', '-O2', '-fsanitize=address,undefined', '-fno-sanitize-recover=all'], ['gcc', '-O3'], ['clang', '-O3']):
            q = subprocess.run([*cc, '-std=c17', '-Wall', '-Wextra', '-Werror', d + '/a.c', '-o', d + '/a'], capture_output=True, text=True)
            r.append(q.stderr[:150] if q.returncode else str(subprocess.run([d + '/a'], capture_output=True).returncode))
    return ' '.join(r)
bad = 0
print('| row | right | wrong |\n| --- | --- | --- |')
for n, g, w in ROWS:
    a = [check(x[0]) + ', runs ' + native(*x) for x in g]; z = [check(x) for x in w]
    bad += sum(x == 'ok' for x in z) + sum(x != 'ok, runs 0 0 0' for x in a)
    print('|', n, '|', '; '.join(a), '|', '; '.join(z), '|')
print('not as expected:', bad)
