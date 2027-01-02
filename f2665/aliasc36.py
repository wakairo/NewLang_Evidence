"""順4「要約だけからCを作る」：前提のとおりの持ち主を1組だけ作って書いたCが、その1組だけで成り立つ事（根が別々、linkの中身、番号）を使っていないか。
助けの関数 h は、持ち主 o と ptr 2本 p・q を受け取る。呼ぶ側は p と q に、同じ根／別の根／o の根を渡す。答えは Python でまねた正解と比べ、ASan・UBSanつきで動かす。
usage: aliasc36.py コンパイラ…   aliasc36.py show 番号"""
import sys,subprocess,tempfile,itertools,collections
from concurrent.futures import ThreadPoolExecutor
OP='Option<ptr<N>>'; Z='exclusive ref<read,LifetimeDomain>'
H=f'struct N {{ k: u8, next: {OP} }}\nstruct Own {{ r: ptr<N>, a: Allocation, d: LifetimeDomain, n: u8 }}\nstruct Rest {{ d: LifetimeDomain, n: u8 }}\nsum Cab {{ Gone(Own), Here(Own), }}\n'
st=lambda p,v:f'{{ let w = ref_from_ptr(write, {p}, z); store(w@k, {v}) }}; '
rd=lambda p,x:f'let {x} = {{ let y = ref_from_ptr(read, {p}, z); read(y@k) }}; '
lk=lambda p,q:f'{{ let w = ref_from_ptr(write, {p}, z); store(w@next, {OP}::Some({q})) }}; '
fl=lambda p,x:f'let {x} = {{ let y = ref_from_ptr(read, {p}, z); match read(y@next) {{ None => {{ u8(100) }}, Some(u) => {{ let y2 = ref_from_ptr(read, u, z); read(y2@k) }}, }} }}; '
# 中身：(Pank, まねる関数)。M は根->[k,next]、P は名前->根、v は値
def b_w(M,P,v): M[P['p']][0]=5; M[P['q']][0]=v; return M[P['p']][0]
def b_w2(M,P,v): M[P['q']][0]=5; M[P['r']][0]=v; return M[P['q']][0]
def b_ad(M,P,v): return 1 if P['p']==P['q'] else 2 if P['p']==P['r'] else 3
def f_(M,a): n=M[a][1]; return 100 if n is None else M[n][0]
def b_l(M,P,v): M[P['p']][1]=P['q']; M[P['q']][0]=v; return f_(M,P['p'])
def b_l2(M,P,v): M[P['p']][1]=P['q']; M[P['q']][1]=P['r']; M[P['r']][0]=v; return f_(M,P['p'])
def b_f(M,P,v): return f_(M,P['q'])
def b_if(M,P,v):
    if M[P['p']][0]<4: M[P['q']][0]=v; return M[P['p']][0]
    return 50
def b_lp(M,P,v):
    for i in range(3): M[P['p']][0]=i; M[P['q']][0]=i+v
    return M[P['p']][0]
def b_r(M,P,v): a=M[P['p']][0]; M[P['r']][0]=v; return a if a==M[P['p']][0] else 77
B={'pに5、qにv、pを読む':(st('p','u8(5)')+st('q','v')+rd('p','x'),b_w),'qに5、rにv、qを読む':(st('q','u8(5)')+st('r','v')+rd('q','x'),b_w2),
 '番地を比べる':('let x = if (addr(p) == addr(q)) { u8(1) } else { if (addr(p) == addr(r)) { u8(2) } else { u8(3) } }; ',b_ad),
 'pからqへlink、qに書き、たどる':(lk('p','q')+st('q','v')+fl('p','x'),b_l),'2つlink':(lk('p','q')+lk('q','r')+st('r','v')+fl('p','x'),b_l2),
 'qのlinkをたどる':(fl('q','x'),b_f),'pの値で分かれる':(rd('p','h')+'let x = if (h < u8(4)) { '+st('q','v')+rd('p','g')+'g } else { u8(50) }; ',b_if),
 'くり返し':('let j = loop (i = u8(0)) { if (i < u8(3)) { '+st('p','i')+st('q','if (v < u8(200)) { i + v } else { v }')+'continue(i + u8(1)); } else { break i; } }; '+rd('p','x'),b_lp),
 '同じままか':(rd('p','g')+st('r','v')+rd('p','h')+'let x = if (g == h) { g } else { u8(77) }; ',b_r)}
# 持ち主の行き先。終える形は、p・q が o の根でない時だけ正しい
DE='let e = loan_exclusive_read(d) { |z| destroy(r, z) }; '
NEW=DE+f'let nr = loan_read(d) {{ |z| initialize(e, N {{ k: v, next: {OP}::None }}, z) }}; '
END=DE+'deallocate(a, erase_slot<N>(e)); '
E={'返す':('Own { r: r, a: a, d: d, n: x }','Own',1),'作り直す':(NEW+'Own { r: nr, a: a, d: d, n: x }','Own',0),'終えて返さない':(END+'Rest { d: d, n: x }','Rest',0),
 '分かれて返す':('if (v < u8(9)) { Own { r: r, a: a, d: d, n: x } } else { '+NEW+'Own { r: nr, a: a, d: d, n: x } }','Own',0),
 '変種':('if (v < u8(9)) { Cab::Here(Own { r: r, a: a, d: d, n: x }) } else { '+NEW+'Cab::Gone(Own { r: nr, a: a, d: d, n: x }) }','Cab',0)}
AR=[('b','b'),('b','c'),('c','b'),('a','b'),('b','a'),('a','a')]; LK=[(None,None),('b','b'),('b','c'),('c','b'),('c','a')]
L=[(b,e,g,l,v) for b in B for e in E for g in AR for l in LK for v in(3,9) if (E[e][2] or 'a' not in g and not(l[1]=='a')) ]
# 1本のプログラムに、同じ h への呼出しを2つ（別の根で1度、組で1度）入れる：Cは1組からだけ作られる
def text(x):
    b,e,g,l,v=x; R=E[e][1]
    h=f'fn h(o: Own, p: ptr<N>, q: ptr<N>, v: u8) -> {R} {{ let Own {{ r, a, d, n }} = o; let x = loan_read(d) {{ |z| {B[b][0]}x }}; {E[e][0]} }}\n'
    fin=lambda p:f'let e{p} = loan_exclusive_read(d) {{ |z| destroy(r{p}, z) }}; deallocate(a{p}, erase_slot<N>(e{p})); '
    FO='let Own { r: fr, a: fa, d: d, n: f9 } = O; let ea = loan_exclusive_read(d) { |z| destroy(fr, z) }; deallocate(fa, erase_slot<N>(ea)); '; tl=fin('b')+fin('c')+'finalize_domain(d); f9'
    aft={'Own':FO.replace('O;','k;')+tl,'Rest':'let Rest { d: d, n: f9 } = k; '+tl,'Cab':'match k { Gone(o8) => { '+FO.replace('O;','o8;')+tl+' }, Here(o9) => { '+FO.replace('O;','o9;')+tl+' }, }'}[R].replace('d: d,','d: dd,').replace('(d)','(dd)')
    pre=f'loan_read(d) {{ |z| {lk("r"+l[0],"r"+l[1])}unit }}; ' if l[0] else ''
    call=f'let k = h(Own {{ r: ra, a: aa, d: d, n: u8(0) }}, r{g[0]}, r{g[1]}, v); '
    one=lambda p,k,i:f'match try_allocate_one<N>() {{ None => {{ u8(0) }}, Some(g{p}) => {{ let OneBacking {{ allocation: a{p}, raw: w{p} }} = g{p}; let s{p} = into_slot<N>(w{p}); let r{p} = loan_read(d) {{ |t| initialize(s{p}, N {{ k: u8({k}), next: {OP}::None }}, t) }}; {i} }}, }}'
    one2=lambda p,k,i:one(p,k,i)
    inner=pre+call+aft
    body='let d = lifetime_domain(); '
    def els(c,ps): return c.replace('None => { u8(0) }','None => { '+''.join(fin(p) for p in ps)+'finalize_domain(d); u8(0) }',1)
    c3=els(one('c',3,inner),'ab'); c2=els(one('b',2,c3),'a'); c1=els(one('a',1,c2),'')
    return H+h+f'export(c) fn go(v: u8) -> u8 {{ {body}{c1} }}\nfn main() -> unit {{ unit }}\n'
def want(x):
    b,e,g,l,v=x; M={'a':[1,None],'b':[2,None],'c':[3,None]}
    if l[0]: M[l[0]][1]=l[1]
    return B[b][1](M,{'p':g[0],'q':g[1],'r':'a'},v)
def one(a):
    i,ks=a; s=text(L[i]); o=[]
    with tempfile.TemporaryDirectory() as d:
        open(d+'/a.nl','w').write(s)
        for j,K in enumerate(ks):
            c=subprocess.run([K,'--check',d+'/a.nl'],capture_output=True,text=True)
            if c.returncode: o.append('断る '+c.stderr.split('\n')[0][-110:] if 0 else '断る'); continue
            if subprocess.run([K,'--emit-c-library',f'{d}/l{j}',d+'/a.nl'],capture_output=True).returncode: o.append('Cにできない'); continue
            open(f'{d}/m{j}.c','w').write(f'#include <stdio.h>\n#include "l{j}.h"\nint main(void){{ printf("%d\\n",(int)go({L[i][4]})); return 0; }}\n')
            g=subprocess.run(['gcc-14','-w','-O1','-fsanitize=address,undefined','-fno-sanitize-recover=all',f'l{j}.c',f'm{j}.c','-o',f'x{j}'],cwd=d,capture_output=True,text=True)
            if g.returncode: o.append('組めない '+g.stderr[:150]); continue
            r=subprocess.run([f'./x{j}'],cwd=d,capture_output=True,text=True); o.append('正しい' if r.returncode==0 and r.stdout.strip()==str(want(L[i])) else f'!!! {r.stdout.strip()} 正解{want(L[i])} '+r.stderr[:80])
    return i,tuple(o)
if __name__=='__main__':
    if sys.argv[1]=='show': print(text(L[int(sys.argv[2])])); sys.exit()
    n=1
    if sys.argv[1][:2]=='-n': n=int(sys.argv.pop(1)[2:])
    C=collections.Counter(); ex={}
    with ThreadPoolExecutor(3) as p:
        for i,o in p.map(one,[(i,sys.argv[1:]) for i in range(0,len(L),n)]): C[o]+=1; ex.setdefault(o,i)
    print(len(L))
    for k,v in C.most_common(20): print(v,k,'例',ex[k],L[ex[k]])
