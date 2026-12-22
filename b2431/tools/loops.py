"""What a loop may carry or update. Each update is written in an ordinary loop, in the same loop
inside an unrelated loan, and in a helper that receives the ref. usage: loops.py OUTDIR"""
import os, sys
D = sys.argv[1]; os.makedirs(D, exist_ok=True)
PRE = "struct P { a: u8, b: u8 }\nsum S { A, B(u8) }\nfn put(q: ref<write,u8>, v: u8) -> unit { store(q, v); unit }\n"
def loop(carry, step, upd, res='unit', init=None):
    c = 'n = u8(0)' + (', ' + carry if carry else ''); s = 'n + u8(1)' + (', ' + step if step else '')
    return f"loop ({c}) {{ if (n < u8(2)) {{ {upd} continue({s}); }} else {{ break {res}; }} }}"
# name: setup, loop, observation of the final state
K = {
 'none':          ('', loop('', '', ''), 'unit'),
 'carry-u8':      ('', loop('v = u8(1)', 'u8(5)', '', 'v'), 'assert(r == u8(5))'),
 'carry-bool':    ('', loop('v = true', 'false', '', 'v'), 'if (r) { assert(u8(0) == u8(1)) } else { unit }'),
 'carry-struct':  ('', loop('p = P { a: u8(1), b: u8(2) }', 'P { a: u8(5), b: u8(6) }', '', 'p'), 'assert(r@a == u8(5))'),
 'carry-struct-same': ('let k = P { a: u8(5), b: u8(2) };', loop('p = k', 'p', '', 'p'), 'assert(r@a == u8(5))'),
 'carry-sum':     ('', loop('s = S::A', 'S::B(u8(5))', '', 's'), 'match r { A => { assert(u8(0) == u8(1)) }, B(v) => { assert(v == u8(5)) } }'),
 'carry-sum-same':('let k = S::B(u8(5));', loop('s = k', 's', '', 's'), 'match r { A => { assert(u8(0) == u8(1)) }, B(v) => { assert(v == u8(5)) } }'),
 'upd-u8':        ('let z = u8(1);', loop('', '', 'loan_write(z) { |w| store(w, u8(5)) };'), 'assert(z == u8(5))'),
 'upd-u8-helper': ('let z = u8(1);', loop('', '', 'loan_write(z) { |w| put(w, u8(5)) };'), 'assert(z == u8(5))'),
 'upd-field':     ('let z = P { a: u8(1), b: u8(2) };', loop('', '', 'loan_write(z@a) { |w| store(w, u8(5)) };'), 'assert(z@a == u8(5))'),
 'upd-field-res': ('let z = P { a: u8(1), b: u8(2) };', loop('', '', 'let old = loan_write(z@a) { |w| replace(w, u8(5)) };', 'n'), 'assert(z@a == u8(5))'),
 'upd-struct':    ('let z = P { a: u8(1), b: u8(2) };', loop('', '', 'loan_write(z) { |w| store(w, P { a: u8(5), b: u8(6) }) };'), 'assert(z@a == u8(5))'),
 'upd-sum':       ('let z = S::A;', loop('', '', 'loan_write(z) { |w| store(w, S::B(u8(5))) };'), 'match z { A => { assert(u8(0) == u8(1)) }, B(v) => { assert(v == u8(5)) } }'),
 'upd-elem':      ('let z = Array<u8,2>{u8(1),u8(2)};', 'loan_write(z) { |a| ' + loop('', '', 'let old = replace(element(array_span(a), usize(0)), u8(5));') + ' }', 'let e = loan_read(z) { |a| read(element(array_span(a), usize(0))) }; assert(e == u8(5))'),
 'upd-elem-loan-inside': ('let z = Array<u8,2>{u8(1),u8(2)};', loop('', '', 'loan_write(z) { |a| let old = replace(element(array_span(a), usize(0)), u8(5)); unit };'), 'let e = loan_read(z) { |a| read(element(array_span(a), usize(0))) }; assert(e == u8(5))'),
 'upd-ref-u8':    ('let z = u8(1);', 'loan_write(z) { |w| ' + loop('', '', 'store(w, u8(5));') + ' }', 'assert(z == u8(5))'),
 'upd-ref-struct':('let z = P { a: u8(1), b: u8(2) };', 'loan_write(z) { |w| ' + loop('', '', 'store(w, P { a: u8(5), b: u8(6) });') + ' }', 'assert(z@a == u8(5))'),
 'read-u8':       ('let z = u8(5);', loop('v = u8(0)', 'loan_read(z) { |w| read(w) }', '', 'v'), 'assert(r == u8(5))'),
 'read-ref-u8':   ('let z = u8(5);', 'loan_read(z) { |w| ' + loop('v = u8(0)', 'read(w)', '', 'v') + ' }', 'assert(r == u8(5))'),
 'nested-loop':   ('', loop('', '', 'let i = ' + loop('', '', '', 'u8(1)').replace('n ', 'm ').replace('n +', 'm +') + ';', 'n'), 'assert(r == u8(2))'),
}
SPECIAL = {
 'shape-field':   ('let z = P { a: u8(1), b: u8(2) };', 'loop (n = usize(0)) { if (n < usize(2)) { let old = loan_write(z@a) { |w| replace(w, u8(5)) }; continue(n + usize(1)); } else { break n; } }', 'assert(z@a == u8(5))'),
 'shape-field-let': ('let z = P { a: u8(1), b: u8(2) };', 'loop (n = usize(0)) { let go = n < usize(2); if (go) { let old = loan_write(z@a) { |w| replace(w, u8(5)) }; continue(n + usize(1)); } else { break n; } }', 'assert(z@a == u8(5))'),
 'shape-field-u8':('let z = P { a: u8(1), b: u8(2) };', 'loop (n = u8(0)) { if (n < u8(2)) { let old = loan_write(z@a) { |w| replace(w, u8(5)) }; continue(n + u8(1)); } else { break n; } }', 'assert(z@a == u8(5))'),
}
for k, (setup, lp, see) in {**K, **SPECIAL}.items():
    body = f"{setup} let r = {lp}; {see}"
    chk = '' if k.startswith('shape') else ''
    for form in ('fn', 'main', 'loan'):
        b = body if form != 'loan' else f"let h = u8(7); loan_read(h) {{ |g| {body} }}"
        t = PRE + (f"fn main() -> unit {{ {b}; unit }}\n" if form == 'main' else f"fn f() -> unit {{ {b} }}\nfn main() -> unit {{ f(); unit }}\n")
        open(f"{D}/{k}.{form}.nl", 'w').write(t)
