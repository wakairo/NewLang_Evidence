#!/usr/bin/env python3
"""rules.py [NEWLANGC]: where §25.11 does not allow a span. Written by hand from the text; every refused input has an allowed twin.
Without a compiler the inputs are printed. With one: exit 1 when an input that must be refused is accepted."""
import subprocess
import sys

A = ' let a = Array<u8,4>{u8(1), u8(2), u8(3), u8(4)};\n'
LEN = 'fn f(v: span<read,u8>) -> usize { len(v) }\n'
CALL = ' let n = loan_read(a) { |r| f(array_span(r)) };\n assert(n == usize(4));\n unit\n'
main = lambda body, a=A: 'fn main() -> unit {\n' + a + body + '}\n'
S = 'span<read,u8>'
R = [
    ('結果型がspan', LEN + main(CALL), f'fn f(v: {S}) -> {S} {{ v }}\n' + main(' let n = loan_read(a) { |r| len(f(array_span(r))) };\n assert(n == usize(4));\n unit\n')),
    ('結果型がOption<span>', LEN + main(CALL), f'fn f(v: {S}) -> Option<{S}> {{ Option<{S}>::Some(v) }}\n' + main(' let n = loan_read(a) { |r| match f(array_span(r)) { None => { usize(0) }, Some(v) => { len(v) }, } };\n assert(n == usize(4));\n unit\n')),
    ('structのfield', 'struct B { n: usize }\nfn f(v: span<read,u8>) -> usize { let b = B { n: len(v) }; b@n }\n' + main(CALL), f'struct B {{ v: {S} }}\nfn f(v: {S}) -> usize {{ let b = B {{ v: v }}; let B {{ v }} = b; len(v) }}\n'.replace('let B { v } = b; len(v)', 'usize(4)') + main(CALL)),
    ('sumの中身', 'sum H { E, F(usize), }\nfn f(v: span<read,u8>) -> usize { match H::F(len(v)) { E => { usize(0) }, F(n) => { n }, } }\n' + main(CALL),
     f'sum H {{ E, F({S}), }}\nfn f(v: {S}) -> usize {{ match H::F(v) {{ E => {{ usize(0) }}, F(w) => {{ len(w) }}, }} }}\n' + main(CALL)),
    ('配列の要素がspan', 'fn f(v: span<read,u8>) -> usize { let b = Array<usize,2>{len(v), len(v)}; loan_read(b) { |r| read(element(array_span(r), usize(0))) } }\n' + main(CALL),
     f'fn f(v: {S}) -> usize {{ let b = Array<{S},2>{{v, v}}; usize(4) }}\n' + main(CALL)),
    ('spanの束縛を貸す', 'fn f(v: span<read,u8>) -> usize { let n = len(v); loan_read(n) { |r| read(r) } }\n' + main(CALL), f'fn f(v: {S}) -> usize {{ loan_read(v) {{ |r| usize(4) }} }}\n' + main(CALL)),
    ('spanの束縛を書込みで貸す', 'fn f(v: span<read,u8>) -> usize { let n = len(v); loan_write(n) { |r| read(r) } }\n' + main(CALL), f'fn f(v: {S}) -> usize {{ loan_write(v) {{ |r| usize(4) }} }}\n' + main(CALL)),
    ('Option<span>の束縛を貸す', f'fn f(v: Option<{S}>) -> usize {{ match v {{ None => {{ usize(0) }}, Some(w) => {{ len(w) }}, }} }}\n' + main(CALL.replace('f(array_span(r))', f'f(Option<{S}>::Some(array_span(r)))')),
     f'fn f(v: Option<{S}>) -> usize {{ loan_read(v) {{ |r| usize(4) }} }}\n' + main(CALL.replace('f(array_span(r))', f'f(Option<{S}>::Some(array_span(r)))'))),
    ('再帰', 'fn g(v: span<read,u8>) -> usize { len(v) }\nfn f(v: span<read,u8>) -> usize { if (len(v) == usize(0)) { usize(0) } else { g(v) } }\n' + main(CALL),
     f'fn f(v: {S}) -> usize {{ if (len(v) == usize(0)) {{ usize(0) }} else {{ f(subspan(v, usize(0), usize(0))) }} }}\n' + main(CALL.replace(' assert(n == usize(4));\n', ''))),
    ('要素がOption', LEN + main(CALL), 'fn f(v: span<read,Option<u8>>) -> usize { len(v) }\n' + main(CALL, ' let a = Array<Option<u8>,4>{Option<u8>::None, Option<u8>::None, Option<u8>::None, Option<u8>::None};\n')),
    ('要素がptr', LEN + main(CALL), 'struct N { k: u8 }\nfn f(v: span<read,ptr<N>>) -> usize { len(v) }\n' + main(' unit\n', '')),
    ('要素の積の中にOption<ptr>', 'struct N { k: u8 }\nfn f(v: span<read,N>) -> usize { len(v) }\n' + main(' unit\n', ''), 'struct N { k: Option<ptr<N>> }\nfn f(v: span<read,N>) -> usize { len(v) }\n' + main(' unit\n', '')),
    ('Optionの中の配列から借りた範囲', LEN + main(CALL), LEN + main(' let o = Option<Array<u8,4>>::Some(a);\n let n = loan_read(o) { |r| match r { None => { usize(4) }, Some(p) => { f(array_span(p)) }, } };\n assert(n == usize(4));\n unit\n')),
    ('readの範囲をwriteの引数へ渡す', 'fn f(v: span<write,u8>) -> usize { len(v) }\n' + main(CALL.replace('loan_read', 'loan_write')), 'fn f(v: span<write,u8>) -> usize { len(v) }\n' + main(CALL)),
]
if len(sys.argv) < 2:
    for n, ok, bad in R:
        print(f'===== {n}\n--- allowed\n{ok}--- refused\n{bad}')
    sys.exit()
wrong = 0
print('| place | allowed twin | must be refused |\n| --- | --- | --- |')
for n, ok, bad in R:
    c = []
    for t in (ok, bad):
        q = subprocess.run([sys.argv[1], '--check', '/dev/stdin'], input=t, capture_output=True, text=True, timeout=60)
        c.append('accepted' if q.returncode == 0 else q.stderr[q.stderr.find('error('):].split(']')[0] + ']')
    wrong += c[1] == 'accepted'
    print(f'| {n} | {c[0]} | {c[1]}{" **FALSE ACCEPTANCE**" if c[1] == "accepted" else ""} |')
sys.exit(wrong > 0)
