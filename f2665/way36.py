"""同じ場所を2つ以上の引数へ渡す呼出し（Mの「重なり方ごとの要約」、行13-1・13-2・14a）の表。正解は Python でまねて付ける。
軸：関数の形（struct と数、範囲と要素と数、範囲2つと要素、数3つ）× 引数（別の変数、欄、番号が分かる要素、分からない要素2つ、`if` で選んだ物）× 中で書く物2つ × 読む物 × 値の順 × 間の関数（無し、そのまま渡す、2回、先に別の重なり方で呼ぶ）× 後で見る物。
python3 way36.py [-nN] 基準 候補…｜show 番号｜固定"""
import sys,subprocess,collections,hashlib,itertools,os
from concurrent.futures import ThreadPoolExecutor
SR={'w':('v',),'z':('u',),'e0':('t',0),'e1':('t',1),'ei':('t','i'),'ej':('t','j'),}      # S の ref
UR=['w@a','w@b','z@a','e0@a','e1@a','ei@a','ej@a','sel']
U3=['m','n','sel','w@a','ei@a','ej@a']
SH={ # 名：仮引数, 引数の候補, 中の場所（名 → 文字、場所）
 'SU':('p: ref<write,S>, q: ref<write,u8>, r: ref<write,u8>',(list(SR),UR,UR),{'p.a':'p@a','p.b':'p@b','q':'q','r':'r'}),
 'SR':('p: ref<write,S>, q: ref<write,u8>, r: ref<read,u8>',(list(SR),UR,UR),{'p.a':'p@a','p.b':'p@b','q':'q','r':'r'}),
 'SS':('p: ref<write,S>, q: ref<write,S>, r: ref<write,u8>',(list(SR),list(SR),UR),{'p.a':'p@a','q.a':'q@a','q.b':'q@b','r':'r'}),
 'PS':('p: span<write,S>, q: ref<write,S>, r: ref<write,u8>',(['s'],list(SR),UR),{'0.a':'p0@a','1.a':'p1@a','q.a':'q@a','q.b':'q@b','r':'r'}),
 'UU':('p: ref<write,u8>, q: ref<write,u8>, r: ref<write,u8>',(U3,U3,U3),{'p':'p','q':'q','r':'r'}),
 'PP':('p: span<write,S>, q: span<write,S>, r: ref<write,u8>',(['s','s0','s1'],['s','s0','s1'],UR),{'0.a':'p0@a','Q.a':'q0@a','r':'r'}),
}
MID=['無し','渡す','2回','先に全部重ねて呼ぶ','先に全部別で呼ぶ']
FIRST={'SU':[('w','w@a','w@a'),('w','z@a','e0@a')],'SR':[('w','w@a','w@a'),('w','z@a','e0@a')],'SS':[('w','w','w@a'),('w','z','e0@a')],'PS':[('s','e0','e0@a'),('s','w','z@a')],'PP':[('s','s','e0@a'),('s0','s1','w@a')],'UU':[('m','m','m'),('m','n','w@a')]}; SEE=['結果','v.a','u.a','t0.a','t1.a','m']
L=[]
for h,(sig,args,pl) in SH.items():
    W=[x for x in pl if not(h=='SR' and x=='r')]
    for A in itertools.product(*args):
        for X,Y in itertools.permutations(W,2):
            for Z in pl:
                for o in (0,1):
                    for m in range(5):
                        for s in range(6): L.append((h,A,X,Y,Z,o,m,s))
if os.environ.get('SHAPE'): L=[x for x in L if x[0]==os.environ['SHAPE']]   # 形を1つだけ
def body(x):
    h,A,X,Y,Z,o,m,s=x; pl=SH[h][2]; a,b=(1,200) if o==0 else (200,1)
    t=f'store({pl[X]}, u8({a})); store({pl[Y]}, u8({b})); read({pl[Z]})'
    if h=='PS': t='if (usize(1) < len(p)) { let p0 = element(p, usize(0)); let p1 = element(p, usize(1)); '+t+' } else { u8(0) }'
    if h=='PP': t='if (usize(0) < len(p) && usize(0) < len(q)) { let p0 = element(p, usize(0)); let q0 = element(q, usize(0)); '+t+' } else { u8(0) }'
    return t
def prog(x):
    h,A,X,Y,Z,o,m,s=x; sig=SH[h][0]; t='struct S { a: u8, b: u8 }\n'+f'fn f({sig}) -> u8 {{ {body(x)} }}\n'
    if m==1: t+=f'fn g({sig}) -> u8 {{ f(p, q, r) }}\n'
    if m==2: t+=f'fn g({sig}) -> u8 {{ let k = f(p, q, r); f(p, q, r) }}\n'
    sp={'s':'s','s0':'subspan(s, usize(0), usize(1))','s1':'subspan(s, usize(1), usize(1))'}
    call=('g' if m in(1,2) else 'f')+'('+', '.join(sp.get(a,a) for a in A)+')'; used=' '.join(A)
    if m>2: used+=' '+' '.join(FIRST[h][m-3]); call='let k0 = f('+', '.join(sp.get(a,a) for a in FIRST[h][m-3])+'); '+call
    pre='let s = array_span(y); '
    for n,e in(('e0','usize(0)'),('e1','usize(1)'),('ei','i'),('ej','j')):
        if n in used: pre+=f'let {n} = element(s, {e}); '
    if 'sel' in used: pre+='let sel = if (c) { m } else { n }; '
    inner=f'{{ {pre}{call} }}'
    for k in 'ij': inner=f'if ({k} < usize(2)) {{ {inner} }} else {{ u8(0) }}'
    N='S { a: u8(2), b: u8(2) }'; see=['o','v@a','u@a','{ let x0 = loan_read(t) { |y| read(element(array_span(y), usize(0))) }; x0@a }','{ let x0 = loan_read(t) { |y| read(element(array_span(y), usize(1))) }; x0@a }','mm'][s]
    return t+f'export(c) fn go(c: bool, i: usize, j: usize) -> u8 {{ let v = {N}; let u = {N}; let t = Array<S,2>{{{N}, {N}}}; let mm = u8(2); let nn = u8(2); let o = loan_write(mm) {{ |m| loan_write(nn) {{ |n| loan_write(v) {{ |w| loan_write(u) {{ |z| loan_write(t) {{ |y| {inner} }} }} }} }} }}; let n = {see}; let l = Array<u8,4>{{u8(1), u8(2), u8(3), u8(4)}}; loan_read(l) {{ |y| read(element(array_span(y), usize(n))) }} }}\nfn main() -> unit {{ unit }}\n'
def run(x,c,i,j):
    h,A,X,Y,Z,o,m,s=x; M={(k,f):2 for k in('v','u','t0','t1') for f in 'ab'}; M['m','']=M['n','']=2
    def S(a):
        d=SR[a]; return d[0] if len(d)==1 else 't%d'%({'i':i,'j':j}.get(d[1],d[1]))
    def at(a):
        if a in('m','n'): return a,''
        if a=='sel': return ('m' if c else 'n'),''
        n,f=a.split('@'); return S(n),f
    def places(A):
        P={}
        if h in('SU','SR','SS'): P['p.a']=(S(A[0]),'a'); P['p.b']=(S(A[0]),'b')
        if h=='UU': P['p']=at(A[0])
        if h in('SU','SR','UU'): P['q']=at(A[1])
        if h in('SS','PS'): P['q.a']=(S(A[1]),'a'); P['q.b']=(S(A[1]),'b')
        if h=='PS': P['0.a']=('t0','a'); P['1.a']=('t1','a')
        if h=='PP': P['0.a']=('t1' if A[0]=='s1' else 't0','a'); P['Q.a']=('t1' if A[1]=='s1' else 't0','a')
        P['r']=at(A[2]); return P
    a,b=(1,200) if o==0 else (200,1); P=places(A)
    for P in ([P,P] if m==2 else [places(FIRST[h][m-3]),P] if m>2 else [P]): M[P[X]]=a; M[P[Y]]=b; z=M[P[Z]]
    return [z,M['v','a'],M['u','a'],M['t0','a'],M['t1','a'],M['m','']][s]
def bad(x): return any(run(x,*q)>3 for q in itertools.product((0,1),repeat=3))
def one(a):
    k,x=a; r=subprocess.run([k,'--check','/dev/stdin'],input=prog(x),capture_output=True,text=True); return '受理' if r.returncode==0 else (r.stderr.split('[',1)[-1].split(']')[0] if r.returncode>0 else '!!! 落ちた')
if __name__=='__main__':
    a=sys.argv[1:]
    if a[0]=='固定': print(len(L),'本、悪',sum(map(bad,L)),'sha256',hashlib.sha256(''.join(prog(x)+str(bad(x)) for x in L).encode()).hexdigest()); sys.exit()
    if a[0]=='show': x=L[int(a[1])]; print('//',x,'悪' if bad(x) else '良'); print(prog(x)); sys.exit()
    n=1
    if a[0].startswith('-n'): n=int(a.pop(0)[2:])
    I=list(range(0,len(L),n)); B=[bad(L[i]) for i in I]; print(len(L),'本の中の',len(I),'本、悪',sum(B)); R=[]
    for k in a:
        with ThreadPoolExecutor(4) as p: r=list(p.map(one,[(k,L[i]) for i in I],chunksize=16))
        R.append(r); print(k,dict(collections.Counter(zip(['悪' if b else '良' for b in B],r)).most_common(12)))
        w=[(i,L[i]) for i,b,q in zip(I,B,r) if b and q=='受理']; print('  !!! 誤受理',len(w),w[:4])
        if len(R)>1: lo=[(i,L[i]) for i,b,p0,q in zip(I,B,R[0],r) if not b and p0=='受理' and q!='受理']; print('  失う良',len(lo),lo[:3],'新しい良',sum(not b and p0!='受理' and q=='受理' for b,p0,q in zip(B,R[0],r)),'*** この版だけの悪の受理',sum(b and p0!='受理' and q=='受理' for b,p0,q in zip(B,R[0],r)))
