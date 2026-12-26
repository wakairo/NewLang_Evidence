# 節へのポインタを運ぶ Option を、くり返しの中から返す（#2544）。同じ仕事を if で書いた時と比べ、死んだ節を使う形（bad）を断るか。
#   python3 retlink.py コンパイラの元 newlangc…
import sys
from limitsrc import run
sys.path.insert(0,sys.argv[1]+'/tests/p2475')
import limits as l
S='on: bool, p: ptr<Node>, q: ptr<Node>, n: usize, stable: ref<read,LifetimeDomain>'; O='Option<ptr<Node>>'; SO,N=O+'::Some',O+'::None'
L=lambda b,e:'loop (i = usize(0)) { if (i < n) { %s continue(i + usize(1)); } else { %s } }'%(b,e)
F={ # 返しうる節。if の形と、くり返しの形
'if':f'if (on) {{ return {SO}(q); }} else {{ unit }}; {N}',
'loop':L(f'if (on) {{ return {SO}(q); }} else {{ unit }};','break unit;')+f'; {N}',
'loop-all':L(f'if (on) {{ return {SO}(q); }} else {{ unit }};',f'return {N};'),
'loop-two':L(f'if (i == usize(1)) {{ return {SO}(p); }} else {{ unit }}; if (i == usize(4)) {{ return {SO}(q); }} else {{ unit }};','break unit;')+f'; {N}',
'loop-read':L(f'let t = next(p, stable); if (on) {{ return t; }} else {{ unit }};','break unit;')+f'; {N}',
'loop-link':L(f'link(p, {SO}(q), stable); if (on) {{ return {SO}(p); }} else {{ unit }};','break unit;')+f'; {N}',
'loop-cut':L(f'if (on) {{ link(p, {N}, stable); return {SO}(p); }} else {{ unit }};','break unit;')+f'; {N}',
}
V='let t = loan_read(life) { |stable| find(pick, p0, p1, usize(3), stable) };\n'
Vn=V.replace('let t =','let t0 =')
U='match t { None => { unit }, Some(node) => { let k = loan_read(life) { |stable| key(node, stable) }; unit }, };\n'
K='let set = loan_read(life) { |stable| link(p0, %s(p1), stable) };\n'%SO
W='let t9 = loan_read(life) { |stable| next(p0, stable) };\nmatch t9 { None => { unit }, Some(node) => { let k = loan_read(life) { |stable| key(node, stable) }; unit }, };\n'
C={ # (終わる前, 終わった後に使う, 先に終わらせる節)
'alive/ok':(V+U,'',None),'stale-q':(V,U,1),'stale-p':(V,U,0),'cut-q':(K+V,W,1),'linked':(K+V+W,'',None)}
# 直和や積に包んだ節へのポインタ。#2544 で初めて通る形
WR={'sum':('sum Found { At(Option<ptr<Node>>), No }\n','Found::At(%s)','Found::No','match t { No => { unit }, At(x) => { %s }, };\n','x'),
'prod':('struct Q { a: Option<ptr<Node>>, b: usize }\nsum Found { At(Q), No }\n','Found::At(Q { a: %s, b: n })','Found::No','match t { No => { unit }, At(z) => { %s }, };\n','z@a'),
'opt':('','Option<Option<ptr<Node>>>::Some(%s)','Option<Option<ptr<Node>>>::None','match t { None => { unit }, Some(x) => { %s }, };\n','x')}
FF={'if':'if (on) { return Q; } else { unit }; N','loop':L('if (on) { return Q; } else { unit };','break unit;')+'; N','loop-all':L('if (on) { return Q; } else { unit };','return N;'),
'loop-two':L('if (i == usize(1)) { return P; } else { unit }; if (i == usize(4)) { return Q; } else { unit };','break unit;')+'; N',
'loop-cut':L('if (on) { link(p, %s, stable); return Q; } else { unit };'%N,'break unit;')+'; N',
# 全部の出口が return で、節をつなぐか切る（d4417b05 で新しく通る所）
'all-cut':L('if (on) { link(p, %s, stable); return Q; } else { unit };'%N,'return N;'),'if-cut':'if (on) { link(p, %s, stable); return Q; } else { return N; }'%N,
'all-cut-both':L('if (on) { link(p, %s, stable); return Q; } else { unit };'%N,'link(p, %s, stable); return N;'%N),'if-cut-both':'if (on) { link(p, %s, stable); return Q; } else { link(p, %s, stable); return N; }'%(N,N),
'all-link':L('if (on) { link(p, %s(q), stable); return N; } else { unit };'%SO,'return N;'),'if-give':'if (on) { link(p, %s(q), stable); return Q; } else { return N; }'%SO,'if-give-both':'if (on) { link(p, %s(q), stable); return Q; } else { link(p, %s(q), stable); return N; }'%(SO,SO),'if-give-other':'if (on) { link(q, %s(p), stable); return Q; } else { link(q, %s(p), stable); return P; }'%(SO,SO),'if-none':'if (on) { return N; } else { return N; }','if-link':'if (on) { link(p, %s(q), stable); return N; } else { return N; }'%SO,
'all-link-cut':L('if (on) { link(p, %s(q), stable); return N; } else { unit };'%SO,'link(p, %s, stable); return N;'%N),'if-link-cut':'if (on) { link(p, %s(q), stable); return N; } else { link(p, %s, stable); return N; }'%(SO,N)}
def wrapped():
    for w,(d,mk,no,m,x) in WR.items():
        ty=no.rsplit('::',1)[0]
        for f,b in FF.items():
            b=b.replace('return Q','return '+mk%(SO+'(q)')).replace('return P','return '+mk%(SO+'(p)')); b=b[:-1]+no if b.endswith('N') else b.replace('return N;',f'return {no};')
            both='both' in f
            use=m%(U.replace('match t ',f'match {x} ')[:-2])
            for c,(pre,post,e) in {'alive/ok':(V+use,'',None),('stale-q/never' if f in('if-link','if-link-cut','all-link','all-link-cut','if-none') else 'stale-q/bad'):(V,use,1),'stale-p':(V,use,0),'hold/ok':(V+m%'unit','',None),('cut-q/ok' if both and 'cut' in f else 'cut-q/bad'):(K+V,W,1),**({'link-q/bad':(V,W,1),'link-alive/ok':(V+W,'',None)} if 'link' in f or f in('if-give','if-give-both') else {})}.items():
                yield f'{w}/{f}/{c}',l.program(2,d+f'fn find({S}) -> {ty} {{ {b} }}\n',pre,post,e)
if __name__=='__main__':
    R={k:{n:run(k,t) for n,t in wrapped()} for k in sys.argv[2:]}
    for n in next(iter(R.values())): r=[R[k][n] for k in R]; print('!!!' if n.endswith('/bad') and any(x[:2]=='OK' for x in r) else '   ',n,r)
if __name__=='__main__':
    for k in sys.argv[2:]:
        print('==',k)
        for f,b in F.items():
            print(f,{c:run(k,l.program(2,f'fn find({S}) -> {O} {{ {b} }}\n',*a)) for c,a in C.items()})
