# 全部の出口が return で、参照の先へ書いてから直和・Option を返す形（PR 2551 の d4417b05 で新しく通る）。
#   python3 exits.py [-v] newlangc…     bad：呼んだ側が、書かれる前の値を信じる／持ち主を忘れる・二度使う。受理なら !!!
# 答え：危険な例はどれも、実際に走る入力がある（値が変わる出口へ、呼ぶ側の引数で届く）。
import sys,collections
from limitsrc import run
H='HeapArray<u8>'; O=f'Option<{H}>'
D=f'struct R {{ a: usize, b: usize }}\nstruct B {{ h: {H}, n: usize }}\nsum A {{ With({H}), Bare }}\nsum N {{ At(usize), Missing }}\nsum W {{ Two(B), No }}\n'
NEW=lambda no,l='usize(2)': f'match try_heap_array<u8>({l}) {{ None => {{ {no} }}, Some(z) => {{ z }}, }}'
READ=lambda i: f'if (usize(0) < len(s)) {{ let e = read(element(s, {i})); unit }} else {{ unit }}'
# 書く先: 仮引数の型, 用意, 貸し方, 書く文（#＝新しい値）, 保つ書き方の値, 変える書き方の値, 使い方
E={
'scalar':('ref<write,usize>','let o = usize(0);','loan_write(o) { |w| CALL }','store(w, #);','usize(0)','n',READ('o')),
'field':('ref<write,R>','let o = R { a: usize(0), b: usize(0) };','loan_write(o) { |w| CALL }','store(w@a, #);','usize(0)','n',READ('o@a')),
'other-field':('ref<write,R>','let o = R { a: usize(0), b: usize(0) };','loan_write(o) { |w| CALL }','store(w@b, #); store(w@a, usize(0));','n','n + usize(0)',READ('o@a')),
'whole':('ref<write,R>','let o = R { a: usize(0), b: usize(0) };','loan_write(o) { |w| CALL }','store(w, R { a: #, b: n });','usize(0)','n',READ('o@a')),
'one-field-ref':('ref<write,usize>','let o = R { a: usize(0), b: usize(0) };','loan_write(o) { |x| let w = x@a; CALL }','store(w, #);','usize(0)','n',READ('o@a')),
'span':('span<write,usize>','let o = Array<usize,2>(usize(0), usize(0));','loan_write(o) { |x| let w = array_span(x); CALL }','if (usize(0) < len(w)) { store(element(w, usize(0)), #); } else { unit };','usize(0)','n',READ('read(element(array_span(loan_read(o) { |q| q }), usize(0)))')),
'heap-field-n':('ref<write,B>','let g0 = '+NEW('END return unit;')+'; let o = B { h: g0, n: usize(0) };','loan_write(o) { |w| CALL }','store(w@n, #);','usize(0)','n',READ('o@n')+'; let B { h: h9, n: n9 } = o; release_heap(h9); unit'),
}
E['sum']=('ref<write,Option<usize>>','let o = Option<usize>::Some(usize(0));','loan_write(o) { |w| CALL }','store(w, Option<usize>::Some(#));','usize(0)','n','match o { None => { unit }, Some(k7) => { '+READ('k7')+' }, }')
E['none']=('ref<write,Option<usize>>','let o = Option<usize>::None;','loan_write(o) { |w| CALL }','store(w, Option<usize>::None);','','','match o { None => { unit }, Some(k7) => { let e = read(element(s, usize(9))); unit }, }')
E['array']=('ref<write,Array<usize,2>>','let o = Array<usize,2>(usize(0), usize(0));','loan_write(o) { |w| CALL }','store(array_get_ref(w, usize(0)), #);','usize(0)','n',READ('o@a'))
E['two']=('ref<write,R>','let o = R { a: usize(0), b: usize(0) };','loan_write(o) { |w| CALL }','store(w@b, n); store(w@a, #);','usize(0)','n',READ('o@a'))
del E['other-field'],E['span'],E['array'],E['none']
# 結果: (型, 出口1の値, 出口2の値, 使い終わり, 持ち主)
R={
'usize':('usize','n','usize(1)','','' ),
'num':('N','N::At(n)','N::Missing','match r { At(k) => { unit }, Missing => { unit }, };',''),
'opt':('Option<usize>','Option<usize>::Some(n)','Option<usize>::None','match r { None => { unit }, Some(k) => { unit }, };',''),
'ans':('A','A::With(h)','A::Bare','match r { Bare => { unit }, With(k) => { release_heap(k) }, };','h'),
'optheap':(O,f'{O}::Some(h)',f'{O}::None','match r { None => { unit }, Some(k) => { release_heap(k) }, };','h'),
'two':('W','W::Two(B { h: h, n: n })','W::No','match r { No => { unit }, Two(b) => { let B { h: h8, n: n8 } = b; release_heap(h8) }, };','h'),
}
def body(form,x1,x2):
    if form=='if': return f'if (c) {{ {x1} }} else {{ {x2} }}'
    if form=='early': return f'if (c) {{ {x1} }} else {{ unit }}; {x2}'
    if form=='loop': return f'loop (i = usize(0)) {{ if (i < n) {{ if (i == usize(1)) {{ {x1} }} else {{ unit }}; continue(i + usize(1)); }} else {{ {x2} }} }}'
    if form=='match': return f'match e {{ None => {{ {x2} }}, Some(q) => {{ {x1} }}, }}'
    if form=='nest': return f'if (c) {{ if (usize(3) < n) {{ {x1} }} else {{ {x2} }} }} else {{ {x2} }}'
def make(e,r,form,w1,w2,own='good'):
    """w1, w2：2つの出口が書く値（keep/change/none）"""
    pt,setup,loan,write,keep,chg,use=E[e]; ty,v1,v2,fin,o=R[r]
    wr=lambda k: '' if k=='none' else write.replace('#',keep if k=='keep' else chg)+' '
    rel='release_heap(h); ' if o else ''
    x1=wr(w1)+('release_heap(h); ' if own=='twice' else '')+f'return {v1};'
    x2=wr(w2)+('' if own=='left' else rel)+f'return {v2};'
    end='release_heap(h); ' if o else ''
    P=f'w: {pt}, '+(f'h: {H}, ' if o else '')+'n: usize, c: bool, e: Option<usize>'; call='find(w, '+('h, ' if o else '')+'n, c, e)'
    su=setup.replace('END ',end); hs=f'let h = {NEW("return unit;")}; ' if o else ''
    return D+f'fn find({P}) -> {ty} {{ {body(form,x1,x2)} }}\nfn go(s: span<read,u8>, n: usize, c: bool, e: Option<usize>) -> unit {{ {hs}{su} let r = {loan.replace("CALL",call)}; {fin} {use} }}\nfn main() -> unit {{ unit }}\n'
F=('if','early','loop','match','nest'); S={}
for e in E:
    for r in R:
        for f in F:
            for a,b in(('keep','keep'),('none','none'),('keep','none'),('change','keep'),('keep','change'),('change','change'),('change','none'),('none','change')):
                S[f'{e}/{r}/{f}/{a}-{b}/'+('bad' if 'change' in(a,b) else 'ok')]=make(e,r,f,a,b)
            if R[r][4]:
                for o in('left','twice'): S[f'{e}/{r}/{f}/{o}/bad']=make(e,r,f,'keep','keep',o)
# 入口の持ち主を、呼ぶ側の場所と入れ替えて返す。長さの事実は残らない
def swap(form,x,use,own=''):
    x1=f'let z9 = {NEW("release_heap(h); "*0+"return "+O+"::None;","n")}; let old = replace(w@h, z9); return {O}::Some(old);' if x=='new' else f'let old = replace(w@h, h); return {O}::Some(old);' if x=='given' else ''
    x2=f'return {O}::None;' if x=='new' else f'return {O}::Some(h);'
    p='' if x=='new' else f'h: {H}, '
    return D+f'fn find(w: ref<write,B>, {p}n: usize, c: bool, e: Option<usize>) -> {O} {{ {body(form,x1,x2)} }}\nfn go(n: usize, c: bool, e: Option<usize>) -> unit {{ let g0 = {NEW("return unit;")}; let o = B {{ h: g0, n: usize(0) }}; '+('' if x=='new' else f'let h = {NEW("let B { h: h9, n: n9 } = o; release_heap(h9); return unit;","n")}; ')+f'let r = loan_write(o) {{ |w| find(w, {"" if x=="new" else "h, "}n, c, e) }}; match r {{ None => {{ unit }}, Some(k) => {{ {own or "release_heap(k)"} }}, }}; loan_read(o) {{ |q| let t = array_span(q@h); {use} }}; let B {{ h: h9, n: n9 }} = o; release_heap(h9) }}\nfn main() -> unit {{ unit }}\n'
G='if (usize(1) < len(t)) { let v = read(element(t, usize(1))); unit } else { unit }'; Y='let v = read(element(t, usize(1))); unit'
for f in F:
    for x in('new','given'):
        S[f'swap/{x}/{f}/len/ok']=swap(f,x,G); S[f'swap/{x}/{f}/len/bad']=swap(f,x,Y); S[f'swap/{x}/{f}/leak/bad']=swap(f,x,G,'unit'); S[f'swap/{x}/{f}/twice/bad']=swap(f,x,G,'release_heap(k); release_heap(k)')
if __name__=='__main__':
    v='-v' in sys.argv; K=[a for a in sys.argv[1:] if a!='-v']; c={k:collections.Counter() for k in K}
    if '--dump' in sys.argv: print(S[sys.argv[-1]]); sys.exit()
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(4) as ex:
        for n,r in zip(S,ex.map(lambda t:[run(k,t) for k in K],S.values())):
            for k,q in zip(K,r):
                ok=n.endswith('/ok'); c[k]['ok' if ok else 'bad',q[:60]]+=1
                if q[:2]=='OK' and not ok or 'OK/' in q: print('!!!',k,n,q)
                elif v and (ok and q!='OK'): print(' x ',k.split('/')[2],n,q)
    for k in K: print(k,len(S)); [print('  ',a,b) for a,b in c[k].most_common(14)]
