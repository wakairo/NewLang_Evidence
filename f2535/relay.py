# 直和を受け取り、同じ直和を返す関数（PR 2541 で中継だけの条件から外れた形）と、全部の腕が return で終わる関数の、手書きの対。python3 relay.py [-v] newlangc
import sys
from owner import D1,A,E1,chk
MK='match try_heap_array<u8>({}) {{ None => {{ {} }}, Some(z) => {{ {} }}, }}'
U='let z = h({}); match z {{ Done => {{ unit }}, Full(x) => {{ {} release_heap(x) }}, }}'
def at(i): return f'loan_read(x) {{ |r| see(read(element(array_span(r), {i}))) }};'
G=f'if (i < n) {{ {at("i")} unit }} else {{ unit }};'
SWAP='match s { Done => { Put::Done }, Full(b) => { release_heap(b); '+MK.format('usize(1)','Put::Done','Put::Full(z)')+' }, }'
KEEP='match s { Done => { Put::Done }, Full(b) => { loan_write(b) { |r| let t = array_span(r); if (usize(0) < len(t)) { store(element(t, usize(0)), u8(7)); unit } else { unit } }; Put::Full(b) }, }'
def P(h,f,sig='s: Put',res='Put',x=''): return D1+x+f'fn h({sig}) -> {res} {{ {h} }}\nfn f(n: usize, m: usize, i: usize, c: bool, d: bool) -> unit {{{f} }}\nfn main() -> unit {{ unit }}\n'
F=A()+' '+U.format('Put::Full(a)','')
S={
'same/ok':P('s',F),'keep/ok':P(KEEP,F),'swap/ok':P(SWAP,F),
# 長さは、別の持ち主へ持ち越さない（keep は同じ物だが、呼ぶ側には分からない）
'len/swap/bad':P(SWAP,A()+' '+U.format('Put::Full(a)',G)),
'len/swap-return/bad':P(SWAP.replace('Put::Done }, Some(z) => { Put::Full(z)','return Put::Done; }, Some(z) => { return Put::Full(z);'),A()+' '+U.format('Put::Full(a)',G)),
'len/checked/ok':P(SWAP,A()+' '+U.format('Put::Full(a)','loan_read(x) { |r| let t = array_span(r); if (i < len(t)) { see(read(element(t, i))) } else { unit } };')),
# 渡した物を失う・2回使う
'lose/bad':P('Put::Done',F),'lose-arm/bad':P('match s { Done => { Put::Done }, Full(b) => { Put::Done }, }',F),
'lose-return/bad':P('match s { Done => { return Put::Done; }, Full(b) => { return Put::Done; }, }',F),
'lose-one-return/bad':P('if (cc()) { return Put::Done; } else { return s; }',F,x='fn cc() -> bool { true }\n'),
'keep-both-return/ok':P('if (cc()) { endput(s); return Put::Done; } else { return s; }',F,x='fn cc() -> bool { true }\n'),
'twice/bad':P('endput(s); s',F),'twice-arm/bad':P('match s { Done => { Put::Done }, Full(b) => { release_heap(b); Put::Full(b) }, }',F),
'twice-return/bad':P('match s { Done => { return s; }, Full(b) => { return Put::Full(b); }, }',F),
'after-call/bad':P('s',A()+' let s = Put::Full(a); let z = h(s); endput(s); endput(z)'),'drop-result/bad':P('s',A()+' h(Put::Full(a)); unit'),
'arg-after/bad':P('s',A()+' let z = h(Put::Full(a)); release_heap(a); endput(z)'),
'chain/ok':P('s',A()+' let z = h(h(h(Put::Full(a)))); endput(z)'),
'loop-carry/bad':P('s',A()+' let s = Put::Full(a); loop (k = usize(0)) { let z = h(s); endput(z); if (k < i) { continue(k + usize(1)); } else { break unit; } }'),
# 確保の前後に return を置く（後からの二重の確認を消した所）
'before/ok':P('if (n < usize(2)) { return s; } else { unit }; let q = '+MK.format('n','return s;','z')+'; endput(s); return Put::Full(q);',A()+' '+U.format('Put::Full(a), n',''),'s: Put, n: usize'),
'before/bad':P('if (n < usize(2)) { return Put::Done; } else { unit }; let q = '+MK.format('n','return s;','z')+'; endput(s); return Put::Full(q);',A()+' '+U.format('Put::Full(a), n',''),'s: Put, n: usize'),
'mid/bad':P('if (n < usize(2)) { return s; } else { unit }; let q = '+MK.format('n','return s;','z')+'; if (n < usize(9)) { return s; } else { endput(s); return Put::Full(q); }',A()+' '+U.format('Put::Full(a), n',''),'s: Put, n: usize'),
'last/bad':P('if (n < usize(2)) { return s; } else { unit }; let q = '+MK.format('n','return s;','z')+'; return Put::Full(q);',A()+' '+U.format('Put::Full(a), n',''),'s: Put, n: usize'),
}
for res,one,two in(('unit','unit','unit'),('usize','usize(1)','n'),('Buf',None,None),('Option<HeapArray<u8>>','Option<HeapArray<u8>>::None','Option<HeapArray<u8>>::Some(q)')):
    if one is None: continue
    q=MK.format('n',f'return {one};','z'); own='Some(q)' in two; e='' if own else 'release_heap(q); '
    use=' h(n);' if res=='unit' else ' see8(h(n));' if res=='usize' else ' match h(n) { None => { unit }, Some(x) => { release_heap(x) }, };'
    X='fn see8(x: usize) -> unit { unit }\n'
    S[f'plain/{res}/ok']=P(f'if (n < usize(2)) {{ return {one}; }} else {{ unit }}; let q = {q}; if (n < usize(9)) {{ release_heap(q); return {one}; }} else {{ {e}return {two}; }}',use+' unit','n: usize',res,X)
    S[f'plain/{res}/first/bad']=P(f'if (n < usize(2)) {{ return {one}; }} else {{ unit }}; let q = {q}; if (n < usize(9)) {{ return {one}; }} else {{ {e}return {two}; }}',use+' unit','n: usize',res,X)
    S[f'plain/{res}/second/bad']=P(f'if (n < usize(2)) {{ return {one}; }} else {{ unit }}; let q = {q}; if (n < usize(9)) {{ release_heap(q); return {one}; }} else {{ return {one}; }}',use+' unit','n: usize',res,X)
    S[f'plain/{res}/operand/bad']=P(f'let q = {q}; two(q, if (n < usize(9)) {{ return {one}; }} else {{ usize(1) }}); return {one};',use+' unit','n: usize',res,X+'fn two(b: HeapArray<u8>, k: usize) -> unit { release_heap(b) }\n')
# 直和の別の腕に、Allocation などの権限を持たせない
for n,Y in(('product','struct Raw { al: Allocation, raw: Storage }\nsum Mix { H(HeapArray<u8>), R(Raw) }\n'),('alloc','sum Mix { H(HeapArray<u8>), R(Allocation) }\n'),('storage','sum Mix { H(HeapArray<u8>), R(Storage) }\n'),('domain','sum Mix { H(HeapArray<u8>), R(LifetimeDomain) }\n')):
    S[f'mixed/{n}-arm/bad']=D1+Y+'fn h(s: Mix) -> Mix { s }\nfn main() -> unit { unit }\n'
# 持ち主を運ぶ直和は貸せない（受理するとCを出す所で止まる）
for n,b in(('put','Put::Full(a)'),('option','Option<HeapArray<u8>>::Some(a)')):
    for m in('read','write'): S[f'lend/{n}/{m}/bad']=P('s',A()+f' let s = {b}; loan_{m}(s) {{ |r| unit }}; '+(E1 if n=='put' else 'match s { None => { unit }, Some(x) => { release_heap(x) }, }'))
if __name__=='__main__':
    for k in [a for a in sys.argv[1:] if a[0]!='-']:
        n=0; c=[0,0]
        for x,t in S.items():
            r=chk(k,t); ok='/ok' in x; w=(r=='OK')!=ok or r=='CRASH'; n+=w; c[ok]+=1
            if w or '-v' in sys.argv: print('!!!' if w and not ok else ' x ' if w else '   ',x,r)
        print(k,'bad %d good %d'%tuple(c),'wrong',n)
