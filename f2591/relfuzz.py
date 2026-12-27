# くり返しの中の数の関係（#2590）と、範囲の大きさの上限の、乱数の試験。候補を見る前（2026-12-28 JST）に書いた
#   python3 relfuzz.py newlangc 本数 [種] [--run] [--size N]   --run：受理した物をCにして、答えと書いた中身を実行器と比べる
#   python3 relfuzz.py newlangc --base                          直す前の形（変えていない12本）を、今の版が受理するか
#   python3 relfuzz.py --show 種                                 1本を見る
# 正しい元の形12本を、木の上で0〜3か所変える（境の<と<=、±1、初期値、変数の取違え、確かめの削除、更新の入替え）。
# 別に書いた実行器で、桁あふれ、引き過ぎ、範囲外、0での割り算を、大きな値と大きな長さも含めて探す。誤りがあるのに受理したら誤受理
import sys,random,subprocess,tempfile,copy,collections
from concurrent.futures import ProcessPoolExecutor
MAX=2**64-1; PM=2**63-1
class Bad(Exception): pass
class Ret(Exception): pass
class Long(Exception): pass
V=lambda n:['v',n]; K=lambda k:['k',k]
def B(o,a,b): return [o,a,b]
LEN=['len']; G=lambda e:['get',e]
# 文: ['let',x,e] ['sel',x,c,a,b] ['if',c,S,T] ['loop',[[x,init]],c,S,[次の値],結果の名前,結果の式] ['put',i,e] ['ret',e] ['call',x,[引数]]
i,c,n,lo,hi,mid,x,y,w,h,k,r,m,a,b,d=map(V,'i c n lo hi mid x y w h k r m a b d'.split())
one=K(1); zero=K(0)
def loop(vs,cond,S,nx,res,out): return ['loop',[[v,e] for v,e in vs],cond,S,nx,res,out]
COUNT=[loop([('i',zero),('c',zero)],B('<',i,LEN),[['sel','q',B('<',G(i),n),B('+',c,one),c]],[B('+',i,one),V('q')],'r',c)]
BS=[loop([('lo',zero),('hi',LEN)],B('<',lo,hi),[['let','mid',B('+',lo,B('/',B('-',hi,lo),K(2)))],['let','v',G(mid)],['sel','lo2',B('<',V('v'),n),B('+',mid,one),lo],['sel','hi2',B('<',V('v'),n),hi,mid]],[V('lo2'),V('hi2')],'r',lo)]
BASE={
'個数':(COUNT+[['ret',r]],None),
'個数で添字':(COUNT+[['if',B('<',r,LEN),[['ret',G(r)]],[]],['ret',r]],None),
'詰める':([loop([('i',zero),('c',zero)],B('<',i,LEN),[['let','v',G(i)],['if',B('<',V('v'),n),[['put',c,V('v')]],[]],['sel','q',B('<',V('v'),n),B('+',c,one),c]],[B('+',i,one),V('q')],'r',c),['ret',r]],None),
'二分探索':(BS+[['ret',r]],None),
'二分探索、和を2で割る':([loop([('lo',zero),('hi',LEN)],B('<',lo,hi),[['let','mid',B('/',B('+',lo,hi),K(2))],['let','v',G(mid)],['sel','lo2',B('<',V('v'),n),B('+',mid,one),lo],['sel','hi2',B('<',V('v'),n),hi,mid]],[V('lo2'),V('hi2')],'r',lo),['ret',r]],None),
'格子':([['if',B('==',w,zero),[['ret',zero]],[]],['if',B('<=',h,B('/',LEN,w)),[],[['ret',one]]],loop([('y',zero),('c',zero)],B('<',y,h),[loop([('x',zero),('d',zero)],B('<',x,w),[['let','v',G(B('+',B('*',y,w),x))]],[B('+',x,one),B('%',V('v'),K(7))],'z',d)],[B('+',y,one),V('z')],'r',c),['ret',r]],None),
'除数':([['if',B('==',n,zero),[['ret',zero]],[]],['sel','d',B('<',w,K(5)),w,one],['let','m',B('/',h,n)],['if',B('<',h,K(9)),[['let','a',B('%',h,n)]],[]],loop([('i',zero),('c',zero)],B('<',i,LEN),[['let','v',B('%',G(i),n)]],[B('+',i,one),V('v')],'r',c),['ret',B('/',r,n)]],None),
'輪の形の置場':([['if',B('==',LEN,zero),[['ret',zero]],[]],['let','a',B('%',n,LEN)],['if',B('<=',w,LEN),[],[['ret',zero]]],['let','b',B('+',a,w)],['sel','m',B('<',b,LEN),b,B('-',b,LEN)],['if',B('<',m,LEN),[['put',m,K(3)]],[]],['ret',B('%',B('+',a,w),LEN)]],None),
'1始まりの個数':([loop([('i',one),('c',zero)],B('<=',i,LEN),[['let','v',G(B('-',i,one))]],[B('+',i,one),B('%',V('v'),K(9))],'r',c),['ret',r]],None),
'後ろから':([loop([('i',LEN),('c',zero)],B('<',zero,i),[['let','v',G(B('-',i,one))]],[B('-',i,one),B('%',V('v'),K(9))],'r',c),['ret',r]],None),
'関数から個数':([['call','k',[n]],['if',B('<',k,LEN),[['put',k,one]],[]],['let','m',B('-',LEN,k)],['ret',m]],COUNT+[['ret',r]]),
'関数から位置':([['call','k',[n]],['call','a',[w]],['if',B('<',k,a),[['let','v',G(k)],['ret',B('-',a,k)]],[]],['ret',B('-',LEN,k)]],BS+[['ret',r]]),
}
CMP=['<','<=','==','!=']; ARI=['+','-','*','/','%']
def nodes(t,out,ctx=None):   # 変えられる場所。式と文の並び
    if isinstance(t,list):
        if t and isinstance(t[0],str) and t[0] in CMP+ARI+['v','k','len','get','sel','if','loop']: out.append(t)
        elif t and all(isinstance(z,list) for z in t): out.append(t)
        for z in t: nodes(z,out)
def names(t,s):
    if isinstance(t,list):
        if len(t)==2 and t[0]=='v': s.add(t[1])
        for z in t: names(z,s)
def mutate(R,P):
    out=[]; nodes(P,out); t=R.choice(out); o=t[0] if isinstance(t[0],str) else None; s=set(); names(P,s); s=sorted(s) or ['n']
    def put(v): t[:]=copy.deepcopy(v)
    if o in('<','<='): put(R.choice([['<=' if o=='<' else '<',t[1],t[2]],[o,t[2],t[1]],[o,t[1],B('+',t[2],one)],[o,B('+',t[1],one),t[2]],['!=',t[1],t[2]]]))
    elif o in('==','!='): put(R.choice([['!=' if o=='==' else '==',t[1],t[2]],['<',t[1],t[2]],['<=',t[1],t[2]]]))
    elif o=='+': put(R.choice([t[1],['+',t[1],K(2)],['-',t[1],t[2]],['+',t[2],t[1]],['*',t[1],t[2]]]))
    elif o=='-': put(R.choice([t[1],['-',t[2],t[1]],['+',t[1],t[2]],['-',t[1],K(2)]]))
    elif o=='*': put(R.choice([['+',t[1],t[2]],['*',t[1],t[1]],['*',t[2],t[1]]]))
    elif o in('/','%'): put(R.choice([['%' if o=='/' else '/',t[1],t[2]],[o,t[2],t[1]],[o,t[1],K(R.randint(0,4))],t[1]]))
    elif o=='v': put(R.choice([V(R.choice(s)),B('+',V(t[1]),one),LEN,B('-',V(t[1]),one)]))
    elif o=='k': put(K(R.choice([max(0,t[1]-1),t[1]+1,2,0])))
    elif o=='len': put(R.choice([B('+',LEN,one),B('-',LEN,one),n,B('*',LEN,K(2)),B('+',LEN,LEN),B('+',B('+',LEN,LEN),K(2)),V(R.choice(s))]))
    elif o=='get': put(R.choice([G(B('+',t[1],one)),t[1]]))
    elif o=='sel': t[2],t[3],t[4]=copy.deepcopy(R.choice([(t[2],t[4],t[3]),(t[2],t[3],t[3]),(t[2],t[4],t[4]),(['<=',*t[2][1:]],t[3],t[4])]))
    elif o=='if': t[2],t[3]=R.choice([(t[3],t[2]),(t[2],[]),([],t[3])])
    elif o=='loop': q=R.randrange(len(t[4])); t[4][q]=copy.deepcopy(R.choice([B('+',t[4][q],one),t[4][q-1],V(t[1][q][0]),t[4][q]]))
    elif len(t)>1 and isinstance(t[0][0],str) and t[0][0] in('let','sel','if','put'):
        q=R.randrange(len(t))
        if t[q][0] in('if','put'): del t[q]
        else: t.insert(q,copy.deepcopy(R.choice([['let','u',G(V(R.choice(s)))],['let','u',B('/',n,V(R.choice(s)))],['put',V(R.choice(s)),V(R.choice(s))],['let','u',B('+',V(R.choice(s)),V(R.choice(s)))]])))
def make(seed):
    R=random.Random(seed); nm=R.choice(sorted(BASE)); P=copy.deepcopy(list(BASE[nm])); size=R.choice([8,8,1,2])
    if P[1] is None: P=[P[0]]
    for _ in range(R.choice([0,1,1,1,2,2,3])): mutate(R,P[R.randrange(len(P))])
    return nm,P,size
T={1:'u8',2:'u16',8:'usize'}
def pe(e,s,top=False):
    o=e[0]
    if o=='v': return e[1]
    if o=='k': return f'usize({e[1]})'
    if o=='len': return 'len(s)'
    if o=='get': g=f'read(element(s, {pe(e[1],s,True)}))'; return g if s==8 else f'usize({g})'
    t=f'{pe(e[1],s)} {o} {pe(e[2],s)}'; return t if top else '{ '+t+' }'
def ps(S,s,ind=1):
    o=''; p='    '*ind
    for t in S:
        q=t[0]
        if q=='let': o+=f'{p}let {t[1]} = {pe(t[2],s,True)};\n'
        elif q=='sel': o+=f'{p}let {t[1]} = if ({pe(t[2],s,True)}) {{ {pe(t[3],s,True)} }} else {{ {pe(t[4],s,True)} }};\n'
        elif q=='if': o+=f'{p}if ({pe(t[1],s,True)}) {{\n{ps(t[2],s,ind+1)}{p}    {"" if t[2] and t[2][-1][0]=="ret" else "unit"}\n{p}}} else {{\n{ps(t[3],s,ind+1)}{p}    {"" if t[3] and t[3][-1][0]=="ret" else "unit"}\n{p}}};\n'
        elif q=='loop': o+=f'{p}let {t[5]} = loop ({", ".join(f"{v} = {pe(e,s,True)}" for v,e in t[1])}) {{\n{p}  if ({pe(t[2],s,True)}) {{\n{ps(t[3],s,ind+1)}{p}    continue({", ".join(pe(e,s,True) for e in t[4])});\n{p}  }} else {{ break {pe(t[6],s,True)}; }}\n{p}}};\n'
        elif q=='put': o+=f'{p}store(element(s, {pe(t[1],s,True)}), {pe(t[2],s,True) if s==8 else T[s]+"(1)"});\n'
        elif q=='ret': o+=f'{p}return {pe(t[1],s,True)};\n'
        elif q=='call': o+=f'{p}let {t[1]} = g(s, {pe(t[2][0],s,True)});\n'
    return o
def text(P,s):
    f=lambda S:ps(S,s)
    return (f'fn g(s: span<write,{T[s]}>, n: usize) -> usize {{\n{f(P[1])}}}\n' if len(P)>1 else '')+f'export(c) fn go(nonnull s: span<write,{T[s]}>, n: usize, w: usize, h: usize) -> usize {{\n{f(P[0])}}}\n'
class Mem:
    def __init__(s,L,data,size): s.L=L; s.d=dict(enumerate(data)); s.z=size; s.t=0
    def get(s,j):
        if not 0<=j<s.L: raise Bad('範囲外')
        return s.d.get(j,(j*7+3)%11)
def ev(e,E,M):
    o=e[0]
    if o=='v': return E[e[1]]
    if o=='k': return e[1]
    if o=='len': return M.L
    if o=='get': return M.get(ev(e[1],E,M))
    p=ev(e[1],E,M); q=ev(e[2],E,M)
    if o=='<': return p<q
    if o=='<=': return p<=q
    if o=='==': return p==q
    if o=='!=': return p!=q
    if o in'/%' and q==0: raise Bad('0で割る')
    v={'+':lambda:p+q,'-':lambda:p-q,'*':lambda:p*q,'/':lambda:p//q,'%':lambda:p%q}[o]()
    if not 0<=v<=MAX: raise Bad('桁あふれ')
    return v
class Out(Exception): pass
def ex(S,E,M,P):
    for t in S:
        M.t+=1
        if M.t>3000: raise Long
        q=t[0]
        if q=='let': E[t[1]]=ev(t[2],E,M)
        elif q=='sel': E[t[1]]=ev(t[3] if ev(t[2],E,M) else t[4],E,M)
        elif q=='if': ex(t[2] if ev(t[1],E,M) else t[3],dict(E),M,P)
        elif q=='loop':
            c=[ev(e,E,M) for _,e in t[1]]
            while 1:
                F=dict(E); F.update(zip([v for v,_ in t[1]],c)); M.t+=1
                if M.t>3000: raise Long
                if not ev(t[2],F,M): E[t[5]]=ev(t[6],F,M); break
                ex(t[3],F,M,P); c=[ev(e,F,M) for e in t[4]]
        elif q=='put':
            j=ev(t[1],E,M); v=ev(t[2],E,M) if M.z==8 else 1; M.get(j); M.d[j]=v
        elif q=='ret': raise Ret(ev(t[1],E,M))
        elif q=='call':
            try: ex(P[1],{'n':ev(t[2][0],E,M)},M,P); raise Bad('戻らない')
            except Ret as z: E[t[1]]=z.args[0]
def run(P,size,L,data,nwh):
    M=Mem(L,data,size)
    try: ex(P[0],dict(zip('nwh',nwh)),M,P); return 'long',0,M     # 値を返さずに終わる形は作らない
    except Ret as z: return 'ok',z.args[0],M
    except Bad as z: return 'bad',str(z),M
    except Long: return 'long',0,M
def inputs(R,size,k):
    lim=PM//size
    for _ in range(k):
        L=R.choice([0,1,2,3,4,5,7,R.randint(0,9),lim,lim-1]) ; vs=[0,1,2,3,L,L+1,max(L-1,0),L//2,R.randint(0,9),MAX,MAX-1,MAX-L,lim,2**32]
        top=MAX if size==8 else 256**size-1
        data=[R.choice([0,1,2,3,R.randint(0,9),min(L,top),min(L+1,top),top]) for _ in range(min(L,12))]
        yield L,data,[R.choice(vs) for _ in 'nwh']
def harness(P,size,R):
    o='#include "lib.h"\n#include <stdio.h>\n#include <stdlib.h>\nint main(void) {\n'; k=0
    for L,data,z in inputs(R,size,60):
        if L>20: continue
        s,v,M=run(P,size,L,data,z)
        if s!='ok': continue
        k+=1; cty={1:'uint8_t',2:'uint16_t',8:'size_t'}[size]
        o+=f'  {{ {cty} *p = malloc({max(L,1)*size}); {"".join(f"p[{j}] = {q}ULL; " for j,q in enumerate(data))} size_t r = go(p, {L}, {", ".join(str(q)+"ULL" for q in z)}); if (r != {v}ULL) {{ printf("{k}: %zu\\n", r); return 1; }} {"".join(f"if (p[{j}] != {M.get(j)}ULL) return 2; " for j in range(L))} free(p); }}\n'
        if k==20: break
    return o+'  return 0;\n}\n'
def job(a):
    k,seed,go=a; nm,P,size=make(seed); R=random.Random(seed+10**9); return check(k,seed,go,nm,P,size,R)
def scoped(P):   # 名前が見える範囲にあるか
    def E(e,s): return all(E(z,s) if isinstance(z,list) else True for z in e[1:]) if e[0]!='v' else e[1] in s
    def S(B,s):
        s=set(s)
        for t in B:
            q=t[0]
            if q=='let': ok=E(t[2],s); s.add(t[1])
            elif q=='sel': ok=all(E(z,s) for z in t[2:]); s.add(t[1])
            elif q=='if': ok=E(t[1],s) and S(t[2],s) and S(t[3],s)
            elif q=='loop':
                ok=all(E(e,s) for _,e in t[1]); u=s|{v for v,_ in t[1]}; ok=ok and E(t[2],u) and E(t[6],u) and S(t[3],u)
                for z in t[3]:
                    if z[0] in('let','sel','call'): u.add(z[1])
                    if z[0]=='loop': u.add(z[5])
                ok=ok and all(E(e,u) for e in t[4]); s.add(t[5])
            elif q=='call': ok=all(E(z,s) for z in t[2]); s.add(t[1])
            else: ok=all(E(z,s) for z in t[1:])
            if not ok: return False
        return True
    return S(P[0],'nwh') and (len(P)<2 or S(P[1],'n'))
def tidy(P):   # 同じ名前の付け直しと、最後が ret でない形を直す
    for S in P:
        if S[-1][0]!='ret': S.append(['ret',K(0)])
    return P
def check(k,seed,go,nm,P,size,R):
    P=tidy(P)
    if not scoped(P): return nm,'作れない',''
    bad=ok=0; why=''
    for L,data,z in inputs(R,size,150):
        s,v,_=run(P,size,L,data,z)
        if s=='bad': bad+=1; why=f'{v} len={L} 先頭={data[:6]} n,w,h={z}'; break
        ok+=s=='ok'
    with tempfile.TemporaryDirectory() as d:
        open(d+'/a.nl','w').write(text(P,size))
        try: q=subprocess.run([k,'--check',d+'/a.nl'],capture_output=True,text=True,timeout=120)
        except subprocess.TimeoutExpired: return nm,'検査が120秒超',str(seed)
        if 'Sanitizer' in q.stderr or 'runtime error' in q.stderr or q.returncode<0: return nm,'コンパイラの異常',q.stderr[:400]
        if q.returncode: return nm,('断る（悪）' if bad else '断る（誤りは見つからない）'),q.stderr[q.stderr.find('[')+1:q.stderr.find(']')]
        if bad: return nm,'誤受理',why
        if go:
            q=subprocess.run([k,'--emit-c-library',d+'/lib',d+'/a.nl'],capture_output=True,text=True)
            if q.returncode: return nm,'Cにならない',q.stderr[:200]
            open(d+'/m.c','w').write(harness(P,size,R)); q=subprocess.run(['gcc-14','-w','-std=c17','-O1','-fsanitize=address,undefined','-fno-sanitize-recover=all',d+'/m.c',d+'/lib.c','-o',d+'/x'],capture_output=True,text=True)
            if q.returncode: return nm,'gccが断る',q.stderr[:300]
            q=subprocess.run([d+'/x'],capture_output=True,text=True)
            if q.returncode: return nm,'答えが違う',(q.stdout+q.stderr)[:300]
    return nm,'受理',''
def main():
    if sys.argv[1]=='--show': nm,P,z=make(int(sys.argv[2])); print('//',nm); print(text(tidy(P),z)); return
    k=sys.argv[1]
    if sys.argv[2]=='--base':
        for nm in BASE:
            for z in(8,1): P=[copy.deepcopy(q) for q in BASE[nm] if q]; r=check(k,0,True,nm,P,z,random.Random(1)); print(nm,T[z],*r[1:])
        return
    n=int(sys.argv[2]); s0=int(sys.argv[3]) if len(sys.argv)>3 and sys.argv[3].isdigit() else 1; C=collections.Counter(); by=collections.Counter(); shown=0
    with ProcessPoolExecutor(4) as p:
        for j,(nm,v,m) in enumerate(p.map(job,[(k,s0+j,'--run' in sys.argv) for j in range(n)],chunksize=16)):
            C[v]+=1; by[v,m if v.startswith('断る（誤') else nm]+=1
            if v not in('受理','作れない') and not v.startswith('断る') and shown<12: shown+=1; print('!!!',v,'種',s0+j,nm,m)
    print(dict(C))
    for (v,m),z in by.most_common(40):
        if v.startswith('断る（誤') or v=='受理': print('  ',v,m,z)
if __name__=='__main__': main()
