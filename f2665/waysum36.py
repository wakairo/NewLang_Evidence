"""直和を借りる引数の変種を1つに決めて要約を作る版（M、行14a）の表。正解は Python でまねて付ける。
軸：腕ごとの文（変種を替える、数を書く、中身を書く、何もしない）3つ × 呼出しの組（別の直和、`if` で選んだ物、番号の分からない要素、続けて2回、先に別の変種で、腕の中から中身も渡す）× 始めの変種 × 間の関数 × 後で見る物
python3 waysum36.py [-nN] 基準 候補…｜show 番号｜固定"""
import sys,itertools; import way36 as W
D='sum T { A(u8), B, C(u8) }\n'; SIG='p: ref<write,T>, x: ref<write,u8>'
ST={'無':('',lambda M,p,x:0),'→B':('store(p, T::B); ',lambda M,p,x:M.__setitem__(p,('B',0))),'→A良':('store(p, T::A(u8(1))); ',lambda M,p,x:M.__setitem__(p,('A',1))),'→C悪':('store(p, T::C(u8(200))); ',lambda M,p,x:M.__setitem__(p,('C',200))),
 'x悪':('store(x, u8(200)); ',lambda M,p,x:put(M,x,200)),'x良':('store(x, u8(1)); ',lambda M,p,x:put(M,x,1)),'中悪':('store(q, u8(200)); ',lambda M,p,x:M.__setitem__(p,(M[p][0],200))),'中→x':('store(x, read(q)); ',lambda M,p,x:put(M,x,M[p][1]))}
def put(M,x,v):
    if x[0]=='pay': M[x[1]]=(M[x[1]][0],v)
    else: M[x]=v
SA=['無','→B','→A良','→C悪','x悪','中悪','中→x']; SB=['無','→A良','→C悪','x良','x悪']; SC=['無','→B','→A良','x良','中→x']
T=['w','z','sel','ei','e0']; CALLS=[(t,) for t in T]+[('w','w'),('z','w'),('w','z'),('ei','w'),('w','sel'),('e0','ei'),('腕',),('残',),('残A',)]   # 残：腕の中で中身の ref を持ったまま呼び、後で読む。残A はAの腕だけ
INI=[('A','B'),('B','A'),('C','B'),('B','C')]; SEE=['結果','x','w数','w=B','z数','e0数']
L=[y for y in itertools.product(SA,SB,SC,CALLS,INI,(0,1),SEE)]
V={'A':'T::A(u8(2))','B':'T::B','C':'T::C(u8(2))'}
def prog(y):
    a,b,c,cs,(v,u),m,s=y
    cp=any('→' in z and z!='中→x' for z in(a,b,c)); w=lambda z,K:ST[z][0].replace('read(q)','q').replace('store(q, u8(200))',f'store(p, T::{K}(u8(200)))') if cp else ST[z][0]   # 直和を替える腕が有れば、値の写しで分ける
    f=f'fn f({SIG}) -> u8 {{ match {'read(p)' if cp else 'p'} {{ A(q) => {{ {w(a,'A')}u8(1) }}, B => {{ {w(b,'B')}u8(200) }}, C(q) => {{ {w(c,'C')}u8(2) }}, }} }}\n'+(f'fn g({SIG}) -> u8 {{ f(p, x) }}\n' if m else ''); k='g' if m else 'f'
    if cs==('腕',): call=f'match w {{ A(r) => {{ {k}(w, r) }}, B => {{ u8(3) }}, C(r) => {{ {k}(w, r) }}, }}'
    elif cs[0][0]=='残': one=f'let o1 = {k}(w, x); let h = read(r); if (o1 == u8(77)) {{ o1 }} else {{ h }}'; call=f'match w {{ A(r) => {{ {one} }}, B => {{ u8(3) }}, C(r) => {{ {one if cs[0]=="残" else "u8(3)"} }}, }}'
    else: call=''.join(f'let o{i} = {k}({t}, x); ' for i,t in enumerate(cs))+f'o{len(cs)-1}'
    pre='let y = array_span(j); let e0 = element(y, usize(0)); '+('let ei = element(y, i); ' if 'ei' in cs else '')+('let sel = if (c) { w } else { z }; ' if 'sel' in cs else '')
    num=lambda e:f'match {e} {{ A(q) => {{ q }}, B => {{ u8(2) }}, C(q) => {{ q }}, }}'
    see=['o','n',num('v'),'match v { A(q) => { u8(1) }, B => { u8(200) }, C(q) => { u8(1) }, }',num('u'),'{ let h = loan_read(t) { |y| read(element(array_span(y), usize(0))) }; '+num('h')+' }'][SEE.index(s)]
    return D+f+f'export(c) fn go(c: bool, i: usize, j: usize) -> u8 {{ let v = {V[v]}; let u = {V[u]}; let t = Array<T,2>{{{V[v]}, {V[u]}}}; let n = u8(2); let o = loan_write(v) {{ |w| loan_write(u) {{ |z| loan_write(t) {{ |j| loan_write(n) {{ |x| if (i < usize(2)) {{ {pre}{call} }} else {{ u8(1) }} }} }} }} }}; let k = {see}; let l = Array<u8,4>{{u8(1), u8(2), u8(3), u8(4)}}; loan_read(l) {{ |y| read(element(array_span(y), usize(k))) }} }}\nfn main() -> unit {{ unit }}\n'
def run(y,cc,i):
    a,b,c,cs,(v,u),m,s=y; z=lambda v:(v,0 if v=='B' else 2); M={'w':z(v),'z':z(u),'t0':z(v),'t1':z(u),'x':2}
    def f(p,x):
        k=M[p][0]; ST[{'A':a,'B':b,'C':c}[k]][1](M,p,x); return {'A':1,'B':200,'C':2}[k]
    at={'w':'w','z':'z','sel':'w' if cc else 'z','ei':'t%d'%i,'e0':'t0'}
    if cs==('腕',): o=3 if M['w'][0]=='B' else f('w',('pay','w'))
    elif cs[0][0]=='残':
        K=M['w'][0]; cp=any('→' in q and q!='中→x' for q in(a,b,c)); op={'A':a,'C':c}.get(K)
        if K=='B' or (K=='C' and cs[0]=='残A'): o=3
        else:
            if cp and (op=='中悪' or '→' in op and op!='中→x'): return 999   # 持ったままの中身が無くなる
            f('w','x'); o=M['w'][1]
    else:
        for t in cs: o=f(at[t],'x')
    if o==999: return 999
    n=lambda q:2 if M[q][0]=='B' else M[q][1]
    return {'結果':o,'x':M['x'],'w数':n('w'),'w=B':200 if M['w'][0]=='B' else 1,'z数':n('z'),'e0数':n('t0')}[s]
def bad(y): return any(run(y,*q)>3 for q in itertools.product((0,1),repeat=2))
W.L=L; W.prog=prog; W.bad=bad
if __name__=='__main__': exec(open(W.__file__).read().split("if __name__=='__main__':\n",1)[1].replace('\n    ','\n')[4:],{**vars(W),'sys':sys})
