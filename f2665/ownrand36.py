"""持ち主（自分の Domain を持つ）を受け取り、1人を返す関数の乱数（#2596 先行着手の2）。正解は、c が真と偽の2通りを Python でまねて動かして付ける。
関数：中身・番号を替える、作り直す、Domain ごと作り直す、読むだけの ptr にする、条件で分ける、下の関数へ渡す、1人を終えて1人を返す。
呼ぶ側：前の ptr と結果の ptr で、読む・書く・番号に使う。2回目の呼出しに新しい人と渡す。最後に終える。
usage: ownrand36.py 種 本数 基準 [本体なし…]     ownrand36.py show 種"""
import sys,random,subprocess,re,collections
from concurrent.futures import ThreadPoolExecutor
import own36
from own36 import TN,T,AT,NO
t=T(1)
class Bad(Exception): pass
class G:
    def __init__(s,seed): s.r=random.Random(seed); s.n=0; s.F=[]
    def k(s): s.n+=1; return s.n
    # 関数の中身。名前 x,y は部品 (r,a,n,d) の変数名の組。文と、まねる命令を同時に作る
    def ops(s,N,lv,deep):
        r=s.r; src=''; op=[]
        for _ in range(r.choice([0,1,1,2])):
            w=r.choice(['k','k','n','re','dom','ro','if','if']); x=r.choice('xy'); v=N[x]
            if w=='k': u=r.choice([1,2,3,250]); src+=f'loan_read({v[3]}) {{ |s| let w = ref_from_ptr(write, {v[0]}, s); store(w@k, u8({u})) }}; '; op.append(('k',x,u))
            elif w=='n': u=r.choice([0,2,250]); m=f'n{s.k()}'; src+=f'let {m} = u8({u}); '; N[x]=(v[0],v[1],m,v[3]); op.append(('n',x,u))
            elif w in('re','dom'):
                i=s.k(); d=v[3]; src+=f'let e{i} = loan_exclusive_read({d}) {{ |x| destroy({v[0]}, x) }}; '
                if w=='dom': src+=f'finalize_domain({d}); let d{i} = lifetime_domain(); '; d=f'd{i}'
                u=r.choice([1,2,250]); src+=f'let r{i} = loan_read({d}) {{ |s| initialize(e{i}, N {{ k: u8({u}), next: {NO} }}, s) }}; '; N[x]=(f'r{i}',v[1],v[2],d); op.append((w,x,u))
            elif w=='ro':
                i=s.k(); src+=f'let r{i} = loan_read({v[3]}) {{ |s| let q = ref_from_ptr(read, {v[0]}, s); ptr_from_ref(q) }}; '; N[x]=(f'r{i}',*v[1:]); op.append(('ro',x))
            elif w=='if':
                u=r.choice([1,3,250]); src+=f'if (c) {{ loan_read({v[3]}) {{ |s| let w = ref_from_ptr(write, {v[0]}, s); store(w@k, u8({u})) }}; unit }} else {{ unit }}; '; op.append(('if',[('k',x,u)],[]))
        return src,op
    def own(s,v): return t.mk(*v)
    def fin(s,N,lv,deep):   # 値で終わる：1人を返し、1人を終える
        r=s.r; z=r.random()
        if deep<2 and z<.3:
            N1=dict(N); N2=dict(N); a,o1=s.ops(N1,lv,2); b,o2=s.ops(N2,lv,2); f1,p1=s.fin(N1,lv,deep+1); f2,p2=s.fin(N2,lv,deep+1)
            return f'if (c) {{ {a}{f1} }} else {{ {b}{f2} }}',[('if',o1+p1,o2+p2)]
        x,y=r.choice(['xy','yx'])
        if lv and z<.6:
            g=r.randrange(lv); nc=r.choice([0,1]); return f'f{g}({s.own(N[x])}, {s.own(N[y])}, {"!c" if nc else "c"})',[('call',g,x,y,nc)]
        i=s.k(); v=N[y]; return f'let e{i} = loan_exclusive_read({v[3]}) {{ |x| destroy({v[0]}, x) }}; deallocate({v[1]}, erase_slot<N>(e{i})); finalize_domain({v[3]}); {s.own(N[x])}',[('end',y),('ret',x)]
    def fn(s,lv):
        N={'x':('xr','xa','xn','xd'),'y':('yr','ya','yn','yd')}; a,o=s.ops(N,lv,0); b,p=s.fin(N,lv,0)
        s.F.append((f'fn f{lv}(x: Own, y: Own, c: bool) -> Own {{ {t.un("x","x")}{t.un("y","y")}{a}{b} }}\n',o+p))
# まねる：根は dict(k,live,dom)、ptr は (根, 書けるか)
def run(F,ops,E,c):
    for o in ops:
        if o[0]=='k':
            p=E[o[1]]['p']
            if not p[1]: raise Bad('権利')
            p[0]['k']=o[2]
        elif o[0]=='n': E[o[1]]['n']=o[2]
        elif o[0] in('re','dom'):
            e=E[o[1]]; e['p'][0]['live']=False
            if o[0]=='dom': e['d']=object()
            e['p']=(dict(k=o[2],live=True,d=e['d']),True)
        elif o[0]=='ro': e=E[o[1]]; e['p']=(e['p'][0],False)
        elif o[0]=='if':
            v=run(F,o[1] if c else o[2],E,c)
            if v is not None: return v
        elif o[0]=='end': E[o[1]]['p'][0]['live']=False
        elif o[0]=='ret': return E[o[1]]
        elif o[0]=='call': return run(F,F[o[1]][1],{'x':E[o[2]],'y':E[o[3]]},(not c) if o[4] else c)
def prog(seed):
    g=G(seed); r=g.r; lv=r.choice([1,1,2,3])
    for i in range(lv): g.fn(i)
    top=lv-1; P={'ar0':None,'br0':None}; src=''; act=[]
    def see(K,names):
        nonlocal src
        for _ in range(r.choice([1,1,2,3])):
            p=r.choice(names+[K+'r']); w=r.choice(['rd','ix','ix','wr','nx']); i=g.k(); act.append((w,K,p,i,u:=r.choice([1,3,250])))
            if w=='wr': src+=f'loan_read({K}d) {{ |s| let q = ref_from_ptr(write, {p}, s); store(q@k, u8({u})) }}; '
            elif w=='nx': src+=f'let o{i} = {{ {AT(K+"n")} }}; '
            else:
                src+=f'let v{i} = loan_read({K}d) {{ |s| let q = ref_from_ptr(read, {p}, s); read(q@k) }}; '
                if w=='ix': src+=f'let o{i} = {{ {AT(f"v{i}")} }}; '
    sw=r.choice([0,1]); src+=f'let k = f{top}({"b, a" if sw else "a, b"}, c); '+t.un('k','k'); act.append(('call',top,sw)); see('k',['ar0','br0'])
    tail=t.end('k')+'u8(1)'; act.append(('fin',r.random()<.06))
    if act[-1][1]: tail='u8(1)'
    body=own36.open2(t,src+tail); text=TN+t.D+''.join(f for f,_ in g.F)+own36.go(body)+'fn main() -> unit { unit }\n'
    why=None
    for c in(True,False):
        try:
            d1,d2=object(),object(); A=dict(p=(dict(k=1,live=True,d=d1),True),n=1,d=d1); B=dict(p=(dict(k=2,live=True,d=d2),True),n=2,d=d2); V={'ar0':A['p'],'br0':B['p']}
            for x in act:
                if x[0]=='call': K=run(g.F,g.F[x[1]][1],{'x':B,'y':A} if x[2] else {'x':A,'y':B},c); V['kr']=K['p']
                elif x[0]=='fin':
                    if x[1]: raise Bad('残す')
                elif x[0]=='nx':
                    if K['n']>3: raise Bad('範囲')
                else:
                    p=V[x[2]]
                    if not p[0]['live']: raise Bad('死')
                    if p[0]['d'] is not K['d']: raise Bad('Domain')
                    if x[0]=='wr':
                        if not p[1]: raise Bad('権利')
                        p[0]['k']=x[4]
                    elif x[0]=='ix' and p[0]['k']>3: raise Bad('範囲')
        except Bad as e: why=str(e); break
    return text,why
if __name__=='__main__':
    if sys.argv[1]=='show': x=prog(int(sys.argv[2])); print('#',x[1]); print(x[0]); sys.exit()
    S,N=int(sys.argv[2-1]),int(sys.argv[2]); X=[prog(S+i) for i in range(N)]
    def one(K,x): q=subprocess.run([K,'--check','/dev/stdin'],input=x[0],capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',q.stderr); return q.returncode,m and m[1]
    b=None
    for K in sys.argv[3:]:
        with ThreadPoolExecutor(4) as e: R=list(e.map(lambda x:one(K,x),X))
        b=b or R; C=collections.Counter((x[1] or '良','受理' if r==0 else m) for x,(r,m) in zip(X,R)); print(K); [print('  ',*k,v) for k,v in sorted(C.items(),key=lambda z:(z[0][0],-z[1]))]
        for i,(x,(r,m)) in enumerate(zip(X,R)):
            if r==0 and x[1]: print('  !!!',S+i,x[1])
            if r==0 and b[i][0]: print('  *** 本体なしだけ受理',S+i)
