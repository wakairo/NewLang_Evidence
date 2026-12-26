# 第14回（#2535）：直和から取り出した持ち主をCに貸し、戻してから返す。貸している間の消費は断る。python3 both.py [-v] newlangc…
import sys,collections
from owner import D1 as D,A,E1,chk
X='''unchecked extern(c) fn fill(d: span<write,u8>) -> usize;
unchecked extern(c) fn look(d: span<read,u8>) -> usize;
unchecked extern(c) fn ok() -> bool;
unchecked extern(c) fn mix(d: span<write,u8>, s: span<read,u8>) -> unit;
'''
F="match s { Done => { unit }, Full(x) => { %s }, }"
P=' let s = Put::Full(a); '
C={
'lend-then-end/ok':A()+P+F%'let k = loan_write(x) { |r| fill(array_span(r)) }; release_heap(x)',
'lend-then-give/ok':' endput(h(n))|fn h(n: usize) -> Put { match try_heap_array<u8>(n) { None => { Put::Done }, Some(b) => { let k = loan_write(b) { |r| fill(array_span(r)) }; if (ok()) { Put::Full(b) } else { release_heap(b); Put::Done } }, } }\n',
'lend-then-give/bad/leak':' endput(h(n))|fn h(n: usize) -> Put { match try_heap_array<u8>(n) { None => { Put::Done }, Some(b) => { let k = loan_write(b) { |r| fill(array_span(r)) }; if (ok()) { Put::Full(b) } else { Put::Done } }, } }\n',
'lend-then-drop/bad/leak':A()+P+F%'let k = loan_write(x) { |r| fill(array_span(r)) }; unit',
'c-says-ended/bad/leak':A()+P+F%'let k = loan_write(x) { |r| fill(array_span(r)) }; if (k == usize(0)) { unit } else { release_heap(x) }',
'end-in-loan/bad/lent':A()+P+F%'loan_write(x) { |r| let k = fill(array_span(r)); release_heap(x) }',
'rebuild-in-loan/bad/lent':A()+P+F%'loan_write(x) { |r| let t = Put::Full(x); let k = fill(array_span(r)); endput(t) }',
'end-then-lend/bad/after':A()+P+F%'release_heap(x); let k = loan_write(x) { |r| fill(array_span(r)) }; unit',
'lend-whole-after/bad/after':A()+P+'let k = loan_write(a) { |r| fill(array_span(r)) }; endput(s)',
'count-is-not-len/bad/len':A()+P+F%'loan_write(x) { |r| let t = array_span(r); let k = fill(t); if (usize(0) < k) { see(read(element(t, k - usize(1)))) } else { unit } }; release_heap(x)',
'count-checked/ok':A()+P+F%'loan_write(x) { |r| let t = array_span(r); let k = fill(t); if (k < len(t)) { see(read(element(t, k))) } else { unit } }; release_heap(x)',
'length-after/ok':A()+P+F%'let n1 = loan_read(x) { |r| len(array_span(r)) }; let k = loan_write(x) { |r| fill(array_span(r)) }; loan_read(x) { |r| if (i < n1) { see(read(element(array_span(r), i))) } else { unit } }; release_heap(x)',
'wrong-length-after/bad/len':A()+P+F%'let k = loan_write(x) { |r| fill(array_span(r)) }; loan_read(x) { |r| if (i < k) { see(read(element(array_span(r), i))) } else { unit } }; release_heap(x)',
'return-in-loan-arm/bad/leak':A()+P+F%'let k = loan_write(x) { |r| fill(array_span(r)) }; if (k == usize(0)) { return unit; } else { unit }; release_heap(x)',
'two-owners/ok':A()+' let b = match try_heap_array<u8>(m) { None => { release_heap(a); return unit; }, Some(zb) => { zb }, };'+P+'match s { Done => { release_heap(b) }, Full(x) => { loan_write(x) { |r| loan_read(b) { |q| mix(array_span(r), array_span(q)) } }; release_heap(x); release_heap(b) }, }',
}
S={}
for k,b in C.items():
    b,h=(b.split('|fn ',1)+[''])[:2] if '|fn ' in b else (b,''); h='fn '+h if h else ''
    S[k]=X+D+h+f'fn f(n: usize, m: usize, i: usize, c: bool, d: bool) -> unit {{{b} }}\nfn main() -> unit {{ unit }}\n'
if __name__=='__main__':
    V='-v' in sys.argv
    for k in [a for a in sys.argv[1:] if a[0]!='-']:
        c=collections.Counter()
        for n,t in S.items():
            r=chk(k,t); g=n.endswith('/ok'); m='!!!' if r=='CRASH' or (r=='OK' and not g) else ' x ' if g and r!='OK' else '   '; c['ok' if g else 'bad',r=='OK']+=1
            if V or m!='   ': print(m,n,r)
        print(k,len(S),dict(c))
