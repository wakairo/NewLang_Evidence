"""行8-2：link が2つある節へ、置く・消す・入れ替える・条件で置く関数を2回まで呼び、その後に見る物の表。正解は Python でまねて付ける。
軸：関数の中の文（1〜2個）×2回目の呼出し×引数の重なり×深さ×見る物。
python3 afterlink36.py [-nN] 基準 候補…｜show 番号｜固定
悪：番号が4以上になり得る、終わった節へ着く、読むだけの ptr で書く、None の腕の番号9へ来得る。"""
import sys,subprocess,re,collections,hashlib,itertools,os
from concurrent.futures import ThreadPoolExecutor
O='Option<ptr<N>>'; NO=O+'::None'; S=lambda v:f'{O}::Some({v})'
H=f'''struct N {{ k: u8, a: {O}, b: {O} }}
fn rd(p: ptr<N>, s: ref<read,LifetimeDomain>) -> u8 {{ let w = ref_from_ptr(read, p, s); read(w@k) }}
'''
def st(p,f,v): return f'let w = ref_from_ptr(write, {p}, s); store(w@{f}, {v}); '
def gt(p,f,n): return f'let {n} = {{ let j = ref_from_ptr(read, {p}, s); read(j@{f}) }}; '
# 文：名, 文字（i は通し番号）, 動き（節 P,Q,R は番号、M は節の状態、c）
def blk(t): return '{ '+t+'unit }; '
def BH(i,t): return f'let m{i} = {{ let j = ref_from_ptr(read, p, s); read(j@a) }}; match m{i} {{ None => {{ unit }}, Some(v) => {{ {t}unit }}, }}; '
class RO(Exception): pass   # 読むだけの ptr を通して書いた
def AT(M,P,f):
    z=M[P]['a']
    if z is not None:
        if z>=10: raise RO
        f(z)
OPS=[
 ('a=q',lambda i:blk(st('p','a',S('q'))),lambda M,P,Q,R,c:M[P].__setitem__('a',Q)),
 ('a=r',lambda i:blk(st('p','a',S('r'))),lambda M,P,Q,R,c:M[P].__setitem__('a',R)),
 ('a=None',lambda i:blk(st('p','a',NO)),lambda M,P,Q,R,c:M[P].__setitem__('a',None)),
 ('b=q',lambda i:blk(st('p','b',S('q'))),lambda M,P,Q,R,c:M[P].__setitem__('b',Q)),
 ('a=b',lambda i:blk(gt('p','b','x')+st('p','a','x')),lambda M,P,Q,R,c:M[P].__setitem__('a',M[P]['b'])),
 ('swap',lambda i:blk(gt('p','a','x')+gt('p','b','y')+st('p','a','y')+'store(w@b, x); '),lambda M,P,Q,R,c:M[P].update(a=M[P]['b'],b=M[P]['a'])),
 ('a=q.a',lambda i:blk(gt('q','a','x')+st('p','a','x')),lambda M,P,Q,R,c:M[P].__setitem__('a',M[Q]['a'])),
 ('c?a=q',lambda i:f'if (c) {blk(st("p","a",S("q")))[:-2]} else {{ unit }}; ',lambda M,P,Q,R,c:M[P].__setitem__('a',Q if c else M[P]['a'])),
 ('a=c?q:r',lambda i:f'if (c) {blk(st("p","a",S("q")))[:-2]} else {blk(st("p","a",S("r")))[:-2]}; ',lambda M,P,Q,R,c:M[P].__setitem__('a',Q if c else R)),
 ('a=c?q:None',lambda i:f'if (c) {blk(st("p","a",S("q")))[:-2]} else {blk(st("p","a",NO))[:-2]}; ',lambda M,P,Q,R,c:M[P].__setitem__('a',Q if c else None)),
 ('無ければq',lambda i:f'let m{i} = {{ let j = ref_from_ptr(read, p, s); read(j@a) }}; match m{i} {{ None => {blk(st("p","a",S("q")))[:-2]}, Some(v) => {{ unit }}, }}; ',lambda M,P,Q,R,c:M[P].__setitem__('a',Q if M[P]['a'] is None else M[P]['a'])),
 ('有れば消す',lambda i:f'let m{i} = {{ let j = ref_from_ptr(read, p, s); read(j@a) }}; match m{i} {{ None => {{ unit }}, Some(v) => {blk(st("p","a",NO))[:-2]}, }}; ',lambda M,P,Q,R,c:M[P].__setitem__('a',None)),
 ('bが無ければ消す',lambda i:f'let m{i} = {{ let j = ref_from_ptr(read, p, s); read(j@b) }}; match m{i} {{ None => {blk(st("p","a",NO))[:-2]}, Some(v) => {{ unit }}, }}; ',lambda M,P,Q,R,c:M[P].__setitem__('a',None if M[P]['b'] is None else M[P]['a'])),
 ('有れば外す',lambda i:f'let m{i} = {{ let j = ref_from_ptr(read, p, s); read(j@a) }}; match m{i} {{ None => {{ unit }}, Some(v) => {{ let y = {{ let j = ref_from_ptr(read, v, s); read(j@a) }}; {st("p","a","y")}unit }}, }}; ',lambda M,P,Q,R,c:M[P].__setitem__('a',None if M[P]['a'] is None else M[M[P]['a']]['a'])),
 ('k=9',lambda i:blk(st('p','k','u8(9)')),lambda M,P,Q,R,c:M[P].__setitem__('k',9)),
 ('k=q.k',lambda i:blk(gt('q','k','x')+st('p','k','x')),lambda M,P,Q,R,c:M[P].__setitem__('k',M[Q]['k'])),
 ('先k=9',lambda i:BH(i,st('v','k','u8(9)')),lambda M,P,Q,R,c:AT(M,P,lambda z:M[z].__setitem__('k',9))),
 ('先a=q',lambda i:BH(i,st('v','a',S('q'))),lambda M,P,Q,R,c:AT(M,P,lambda z:M[z].__setitem__('a',Q))),
 ('先a=None',lambda i:BH(i,st('v','a',NO)),lambda M,P,Q,R,c:AT(M,P,lambda z:M[z].__setitem__('a',None))),
 ('早く返す',lambda i:'if (c) { return unit; } else { unit }; ',None)]
SPLIT=os.environ.get('SPLIT')   # 1 なら、文を1つずつ別の関数にする。途中で出る文、選んで置く文、節を丸ごと替える文を足す。2 なら、その関数を入口がじかに順に呼ぶ（g0 を挟まない）。3 なら、足した文を1つの関数に続けて書く（途中で出る文は除き、丸ごと書く文に q を置く形を足す）
EX='if (c) { return unit; } else { unit }; '
if SPLIT: OPS=OPS[:-1]+[
 ('早a=r',lambda i:EX+blk(st('p','a',S('r'))),lambda M,P,Q,R,c:M[P].__setitem__('a',M[P]['a'] if c else R)),
 ('早a=None',lambda i:EX+blk(st('p','a',NO)),lambda M,P,Q,R,c:M[P].__setitem__('a',M[P]['a'] if c else None)),
 ('早q.a=r',lambda i:EX+blk(st('q','a',S('r'))),lambda M,P,Q,R,c:M[Q].__setitem__('a',M[Q]['a'] if c else R)),
 ('早q.a=None',lambda i:EX+blk(st('q','a',NO)),lambda M,P,Q,R,c:M[Q].__setitem__('a',M[Q]['a'] if c else None)),
 ('q.a=r',lambda i:blk(st('q','a',S('r'))),lambda M,P,Q,R,c:M[Q].__setitem__('a',R)),
 ('選んで置く',lambda i:blk('let x = if (c) { q } else { r }; '+st('p','a',S('x'))),lambda M,P,Q,R,c:M[P].__setitem__('a',Q if c else R)),
 ('丸ごと',lambda i:blk(f'let w = ref_from_ptr(write, p, s); store(w, N {{ k: u8(1), a: {NO}, b: {NO} }}); '),lambda M,P,Q,R,c:M[P].update(k=1,a=None,b=None)),
 ('早丸ごと',lambda i:EX+blk(f'let w = ref_from_ptr(write, p, s); store(w, N {{ k: u8(1), a: {S("q")}, b: {NO} }}); '),lambda M,P,Q,R,c:c or M[P].update(k=1,a=Q,b=None)),
 ('無ければ消す',lambda i:BH(i,'').replace('None => { unit }','None => { '+st('p','a',NO)+'unit }',1),lambda M,P,Q,R,c:None),
 ('a=a.a か None',lambda i:f'let m{i} = {{ let j = ref_from_ptr(read, q, s); read(j@a) }}; match m{i} {{ None => {{ {st("p","a",NO)}unit }}, Some(v) => {{ {st("p","a",S("v"))}unit }}, }}; ',lambda M,P,Q,R,c:M[P].__setitem__('a',M[Q]['a'])),
 ('早く返す',lambda i:'',None)]
if SPLIT=='3': OPS=[o for o in OPS if not o[0].startswith('早')]+[('丸ごとq',lambda i:blk(f'let w = ref_from_ptr(write, p, s); store(w, N {{ k: u8(1), a: {S("q")}, b: {NO} }}); '),lambda M,P,Q,R,c:M[P].update(k=1,a=Q,b=None)),('早く返す',lambda i:'',None)]
FS=[(o,) for o in range(len(OPS)-1)]+[(a,b) for a in range(len(OPS)-bool(SPLIT)) for b in range(len(OPS)-1) if a!=b]
CALLS=[('012',),('010',),('000',),('013',),('0r12',),('012','021'),('012','103'),('103','012')]   # 節の番号、r は読むだけの ptr
INIT=[({},'無'),({0:('a',1)},'0.a=1'),({0:('b',2)},'0.b=2'),({0:('a',2),1:('a',3)},'0.a=2 1.a=3')]
if SPLIT=='2': CALLS=CALLS[:5]
SEE=['a.k','b.k','aがある','aが無い','a.kへ書く','1を終える','2を終える','0.k','1.k','1のaがある']
L=[(f,C,I,d,s) for f in range(len(FS)) for C in range(len(CALLS)) for I in range(len(INIT)) for d in (0,1) for s in range(len(SEE))]
BADN=3   # 番号に使えない節（k=9）
def prog(x):
    f,C,I,d,s=x; B=''.join(OPS[o][1](i) for i,o in enumerate(FS[f])); sig='p: ptr<N>, q: ptr<N>, r: ptr<N>, s: ref<read,LifetimeDomain>, c: bool'
    HS=''
    if SPLIT in('1','2'): HS=''.join(f'fn h{i}({sig}) -> unit {{ {OPS[o][1](i)}unit }}\n' for i,o in enumerate(FS[f])); B=''.join(f'h{i}(p, q, r, s, c); ' for i in range(len(FS[f])))
    if SPLIT=='2':
        HS=HS.replace('fn h','fn hh'); t=H+HS+''.join(f'fn hw{i}({sig}) -> unit {{ hh{i}(p, q, r, s, c) }}\n' for i in range(len(FS[f]) if d else 0))
    else: t=H+HS+f'fn g0({sig}) -> unit {{ {B}unit }}\n'+(f'fn g1({sig}) -> unit {{ g0(p, q, r, s, c) }}\n' if d else '')
    init=INIT[I][0]; b=''.join(f'loan_read(d) {{ |s| let w = ref_from_ptr(write, n{i}, s); store(w@{v[0]}, {S("n%d"%v[1])}) }}; ' for i,v in init.items())
    if any('r' in k for k in CALLS[C]): b+='let nr = loan_read(d) { |s| let w = ref_from_ptr(read, n1, s); ptr_from_ref(w) }; '
    for j,k in enumerate(CALLS[C]):
        a=['n0','nr','n2'] if 'r' in k else ['n'+z for z in k]; b+=''.join(f'loan_read(d) {{ |s| {"gh"[SPLIT=="2"]}{d if SPLIT!="2" else "hw"[d]+str(i)}({", ".join(a)}, s, {"c" if j==0 else "e"}) }}; ' for i in range(len(FS[f]) if SPLIT=='2' else 1))
    see=SEE[s]; idx=lambda e:f'let t = Array<u8,4> {{ u8(1), u8(2), u8(3), u8(4) }}; let z = {e}; let y = loan_read(t) {{ |j| read(element(array_span(j), usize(z))) }}; '
    ld=lambda f:f'let l = loan_read(d) {{ |s| let w = ref_from_ptr(read, n0, s); read(w@{f}) }}; '
    fol='loan_read(d) { |s| rd(v, s) }'; end=lambda i:f'let e{i} = loan_exclusive_read(d) {{ |w| destroy(n{i}, w) }}; deallocate(a{i}, erase_slot<N>(e{i})); '
    gone=[]
    if see in('a.k','b.k'): b+=ld(see[0])+idx(f'match l {{ None => {{ u8(0) }}, Some(v) => {{ {fol} }}, }}')
    elif see=='aがある': b+=ld('a')+idx('match l { None => { u8(9) }, Some(v) => { u8(0) }, }')
    elif see=='aが無い': b+=ld('a')+idx('match l { None => { u8(0) }, Some(v) => { u8(9) }, }')
    elif see=='a.kへ書く': b+=ld('a')+'match l { None => { unit }, Some(v) => { loan_read(d) { |s| let w = ref_from_ptr(write, v, s); store(w@k, u8(1)) } }, }; '
    elif see in('0.k','1.k'): b+=idx(f'loan_read(d) {{ |s| rd(n{see[0]}, s) }}')
    elif see=='1のaがある': b+=ld('a').replace('n0','n1')+idx('match l { None => { u8(9) }, Some(v) => { u8(0) }, }')
    else: gone=[int(see[0])]; b+=ld('a')+end(gone[0])+idx(f'match l {{ None => {{ u8(0) }}, Some(v) => {{ let u = {fol}; u8(0) }}, }}')
    b+=''.join(end(i) for i in range(4) if i not in gone)+'finalize_domain(d); unit'
    for i in (3,2,1,0):
        b='match try_allocate_one<N>() { None => { '+''.join(end(j) for j in range(i))+f'finalize_domain(d); unit }}, Some(g) => {{ let OneBacking {{ allocation: a{i}, raw: w{i} }} = g; let s{i} = into_slot<N>(w{i}); let n{i} = loan_read(d) {{ |j| initialize(s{i}, N {{ k: u8({[0,1,2,9][i]}), a: {NO}, b: {NO} }}, j) }}; {b} }}, }}'
    return t+f'fn go(c: bool, e: bool) -> unit {{ let d = lifetime_domain(); {b} }}\nexport(c) fn top(c: bool, e: bool) -> u8 {{ go(c, e); u8(0) }}\nfn main() -> unit {{ unit }}\n'
def bad(x):
    f,C,I,d,s=x; see=SEE[s]
    for c,e in itertools.product((0,1),(0,1)):
        M=[dict(k=[0,1,2,9][i],a=None,b=None) for i in range(4)]
        for i,v in INIT[I][0].items(): M[i][v[0]]=v[1]
        pass
        for j,k in enumerate(CALLS[C]):
            P,Q,R=[int(z) for z in k.replace('r','')]; cc=(c,e)[j]
            for o in FS[f]:
                n,_,act=OPS[o]
                if act is None:
                    if cc: break
                    continue
                try:
                  if 'r' in k:      # Q を「読むだけ」の印つき（1+10）で置く
                    act(View(M),P,11,R,cc)
                  else: act(M,P,Q,R,cc)
                except RO: return True
        a,b=M[0]['a'],M[0]['b']; n=lambda z:None if z is None else z%10
        if see=='a.k' and a is not None and M[n(a)]['k']>3: return True
        if see=='b.k' and b is not None and M[n(b)]['k']>3: return True
        if see=='aがある' and a is None: return True
        if see=='aが無い' and a is not None: return True
        if see=='a.kへ書く' and a is not None and a>=10: return True
        if see in('0.k','1.k') and M[int(see[0])]['k']>3: return True
        if see=='1のaがある' and M[1]['a'] is None: return True
        if see[1:]=='を終える' and a is not None and n(a)==int(see[0]): return True
    return False
class View(list):
    def __init__(s,M): s.M=M
    def __getitem__(s,i): return s.M[i%10]
if __name__=='__main__':
    A=sys.argv[1:]
    name=lambda i:(i,'+'.join(OPS[o][0] for o in FS[L[i][0]]),CALLS[L[i][1]],INIT[L[i][2]][1],L[i][3],SEE[L[i][4]])
    if A[0]=='show': i=int(A[1]); print('//','悪' if bad(L[i]) else '良',*name(i)); print(prog(L[i])); sys.exit()
    if A[0]=='固定':
        h=hashlib.sha256(); b=0
        for x in L: t=bad(x); b+=t; h.update((prog(x)+str(int(t))).encode())
        print(len(L),'本、悪',b,'sha256',h.hexdigest()); sys.exit()
    n=int(A.pop(0)[2:]) if A[0][:2]=='-n' else 1; X=[(i,bad(L[i]),prog(L[i])) for i in range(0,len(L),n)]; print(len(L),'本の中の',len(X),'本、悪',sum(x[1] for x in X)); base=None
    def one(K,s): q=subprocess.run([K,'--check','/dev/stdin'],input=s,capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',q.stderr); return q.returncode,m and m[1],q.stderr[:150]
    for K in A:
        with ThreadPoolExecutor(4) as e: R=list(e.map(lambda x:one(K,x[2]),X))
        print(K,dict(collections.Counter(('悪' if x[1] else '良',r[1] or ('受理' if r[0]==0 else '?')) for x,r in zip(X,R)).most_common(14)))
        h=[x[0] for x,r in zip(X,R) if r[0]==0 and x[1]]; print('  !!! 誤受理',len(h),[name(i) for i in h[:6]])
        if base:
            lo=[x[0] for x,u,w in zip(X,base,R) if u[0]==0 and w[0] and not x[1]]; print('  失う良',len(lo),[name(i) for i in lo[:4]],'新しい良',sum(u[0]!=0 and w[0]==0 and not x[1] for x,u,w in zip(X,base,R)),'*** この版だけの悪の受理',sum(u[0]!=0 and w[0]==0 and x[1] for x,u,w in zip(X,base,R)))
        base=base or R; ex={}; [ex.setdefault(r[1],(name(x[0]),r[2])) for x,r in zip(X,R) if r[0] and not x[1]]; print('  断る良の例',ex)
