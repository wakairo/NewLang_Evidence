"""持ち主をくり返しの変数や break で運ぶ形（#2557、PR 2566）の乱数。 python3 loopown.py 開始 終了 newlangc…
持ち主は LifetimeDomain か、確保1つの OneBacking。模型は全部の入力で動かし、二重の後始末、使い終えた名前の再使用、片付け忘れを見つける。
`!!!` は、悪い入力があるのに受理した物。RUN=1 で、受理した物をCにして ASan つきで動かす。"""
import random,subprocess,sys,collections,os,tempfile
from concurrent.futures import ProcessPoolExecutor
class Bad(Exception): pass
class Ret(Exception): pass
class Brk(Exception): pass
class Cnt(Exception): pass
def gen(seed):
    R=random.Random(seed); kind=R.choice(['dom','grant']); k=[0]
    def nv(p='o'): k[0]+=1; return f'{p}{k[0]}z'
    err=R.choice([0,0,.06,.15])
    def pick(live,dead): return R.choice(dead) if dead and R.random()<err else R.choice(live) if live else None
    def cond(): return R.choice([('i',R.randrange(3)),('n',R.randrange(3)),('c',),('n',R.randrange(3))])
    # live: 名前の一覧。inner: この範囲で片付けが要る名前。loop: (変数の一覧, 運ぶ数, 出る型)
    def close(L,live,dead,keep):
        for x in [y for y in live if y not in keep]:
            if R.random()<err: continue
            L.append(('end',x)); live.remove(x); dead.append(x)
    def seq(live,dead,d,loop):
        """文の列。末尾で必ず出る（loop の中）か、普通に終わる"""
        L=[]; live=list(live); dead=list(dead)
        for _ in range(R.randint(0,2)):
            r=R.random(); x=pick(live,dead)
            if r<.25 and x: y=nv(); L.append(('mv',y,x)); (live.remove(x),dead.append(x)) if x in live else 0; live.append(y)
            elif r<.4 and kind=='dom' and len(live)<4: y=nv(); L.append(('new',y)); live.append(y)
            elif r<.5 and x and kind=='dom': L.append(('use',x))
            elif r<.6 and x: L.append(('end',x)); (live.remove(x),dead.append(x)) if x in live else 0
            elif r<.75 and d<2:
                A,la=arm(live,dead,d+1,loop); B,lb=arm(live,dead,d+1,loop)
                L.append(('if',cond(),A,B)); new=la if la is not None else lb
                if new is None: return L,None
                dead+=[y for y in live if y not in new]; live=[y for y in live if y in new]
            elif r<.95 and d<2: x=loopst(L,live,dead,d); 
        return L,(live,dead)
    def arm(live,dead,d,loop):
        r=R.random()
        if r<.35 and (loop or True): 
            L,s=seq(live,dead,2,loop)
            if s: L+=leave(s[0],s[1],loop)
            return L,None
        L=[]
        if live and R.random()<.3*(1 if err else .3): x=R.choice(live); L.append(('end',x)); return L,[y for y in live if y!=x]
        return L,list(live)
    def leave(live,dead,loop):
        live=list(live); dead=list(dead); L=[]
        r=R.random()
        if loop is None or r<.25: close(L,live,dead,[]); return L+[('ret',)]
        P,outer,out,deep=loop
        if r<.6:
            own=[y for y in live if y not in outer]; keep=[]
            for q in P:   # 普通は、受け取った物をそのまま渡す
                g=[y for y in own if y not in keep]
                if not g: x=pick([],dead) or q
                else: x=q if q in g and R.random()<.8 else R.choice(g)
                keep.append(x)
            if R.random()<err: R.shuffle(keep)
            close(L,live,dead,keep+list(outer)); return L+[('cnt',keep)]
        if out:
            g=[y for y in live if y not in outer] or live; x=R.choice(g) if g else pick([],dead)
            if x is None: return L+[('ret',)] if not live else (close(L,live,dead,[]) or L+[('ret',)])
            close(L,live,dead,[x]+list(outer)); return L+[('brk',x)]
        close(L,live,dead,list(outer)); return L+[('brk',None)]
    def loopst(L,live,dead,d):
        m=R.choice([0,1,1,1,2]); src=[]
        for _ in range(min(m,len(live))): x=R.choice([y for y in live if y not in src]); src.append(x)
        P=[nv('p') for _ in src]; outer=[y for y in live if y not in src]
        capture=outer if R.random()<.5 else []; out=R.random()<.6 and (P or capture)
        ctx=(P,capture,out,d)
        body=[]; lv=P+([] if not capture else capture); 
        T,s=seq(lv,dead+src,d+1,ctx) if R.random()<.7 else ([],(list(lv),dead+src))
        if s:
            A=leave(s[0],s[1],ctx); B=leave(s[0],s[1],ctx)
            T.append(('if',R.choice([('i',R.randrange(1,3)),('i',R.randrange(1,3)),cond()]),A,B))
        y=nv() if out else None; it=nv('it')
        L.append(('loop',it,P,src,T,y))
        for x in src: live.remove(x); dead.append(x)
        if y: live.append(y)
    first=[nv() for _ in range(R.choice([1,1,2]))]
    L,s=seq(first,[],0,None); 
    if s:
        live,dead=s
        if not any(x[0]=='loop' for x in L): loopst(L,live,dead,0)
        close(L,live,dead,[]); L.append(('fin',))
    return R,kind,first,L
def text(kind,first,L):
    def bl(L,it,un='unit '): 
        s=''
        for x in L:
            q=x[0]
            if q=='mv': s+=f'let {x[1]} = {x[2]}; '
            elif q=='new': s+=f'let {x[1]} = lifetime_domain(); '
            elif q=='use': s+=f'loan_read({x[1]}) {{ |s| unit }}; ' if kind=='dom' else 'unit; '
            elif q=='end': s+=f'finalize_domain({x[1]}); ' if kind=='dom' else f'close({x[1]}); '
            elif q=='if':
                c=x[1]; C='c' if c[0]=='c' else f'{it if c[0]=="i" and it else "n"} < usize({c[1]})'
                s+=f'if ({C}) {{ {bl(x[2],it)}}} else {{ {bl(x[3],it)}}}; '
            elif q=='loop': s+=(f'let {x[5]} = ' if x[5] else '')+f'loop ({x[1]} = usize(0)'+''.join(f', {p} = {v}' for p,v in zip(x[2],x[3]))+f') {{ {bl(x[4],x[1],"")}}}; '
            elif q=='ret': return s+'return unit; '
            elif q=='brk': return s+f'break {x[1] or "unit"}; '
            elif q=='cnt': return s+f'if ({it} < usize(4)) {{ unit }} else {{ trap(); unit }}; continue({it} % usize(9) + usize(1)'.replace(f'if ({it} < usize(4)) {{ unit }} else {{ trap(); unit }}; ','').replace(f'{it} % usize(9) + usize(1)',f'next({it})')+''.join(', '+v for v in x[1])+'); '
        return s+un
    close='' if kind=='dom' else 'fn close(g: OneBacking) -> unit { let OneBacking { allocation: a, raw: r } = g; deallocate(a, r) }\n'
    b=bl(L,None)
    nx='fn next(i: usize) -> usize { let j = i % usize(9); j + usize(1) }\n'
    if kind=='dom': body=''.join(f'let {x} = lifetime_domain(); ' for x in first)+b
    else:
        body=b
        for j,x in reversed(list(enumerate(first))): body=f'match try_allocate_one<u8>() {{ None => {{ {"".join(f"close({y}); " for y in first[:j])}unit }}, Some({x}) => {{ {body}}}, }}'
    return close+nx+f'fn work(n: usize, c: bool) -> unit {{ {body} }}\n'
def run(first,L,n,c):
    live=set(); cnt=[0,0]
    def new(): cnt[0]+=1; live.add(cnt[0]); return cnt[0]
    def take(E,x):
        t=E.get(x)
        if t is None: raise Bad
        E[x]=None; return t
    def go(L,E,i):
        for x in L:
            cnt[1]+=1
            if cnt[1]>400: raise OverflowError
            q=x[0]
            if q=='mv': E[x[1]]=take(E,x[2])
            elif q=='new': E[x[1]]=new()
            elif q=='use':
                if E.get(x[1]) is None: raise Bad
            elif q=='end': live.discard(take(E,x[1]))
            elif q=='if':
                w=x[1]; go(x[2] if (c if w[0]=='c' else (i if w[0]=='i' and i is not None else n)<w[1]) else x[3],E,i)
            elif q=='loop':
                a=[take(E,v) for v in x[3]]; j=0
                while 1:
                    I=E; own=set(I)
                    for p,t in zip(x[2],a): I[p]=t
                    try: go(x[4],I,j); raise Bad
                    except Cnt as e: a=[take(I,v) for v in e.args[0]]; out=None; stop=False
                    except Brk as e: out=take(I,e.args[0]) if e.args[0] else None; stop=True
                    for z in [z for z in I if z not in own]:
                        if I[z] is not None: raise Bad
                        del I[z]
                    if stop: break
                    j=j%9+1
                if x[5]: E[x[5]]=out
            elif q=='ret': raise Ret
            elif q=='brk': raise Brk(x[1])
            elif q=='cnt': raise Cnt(x[1])
    E={x:new() for x in first}
    try: go(L,E,None)
    except Ret: pass
    if live: raise Bad
def one(a):
    seed,K,go=a; R,kind,first,L=gen(seed); s=text(kind,first,L); bad=False; ok=[]
    for n in range(4):
        for c in (True,False):
            try: run(first,L,n,c); ok.append((n,c))
            except Bad: bad=True
            except OverflowError: pass
    r=[]
    for N in K:
        q=subprocess.run([N,'--check','/dev/stdin'],input=s+'fn main() -> unit { unit }\n',capture_output=True,text=True)
        if q.returncode: x=q.stderr.split('[')[1].split(']')[0] if '[' in q.stderr else 'crash '+q.stderr[:60]
        elif bad: x='!!!'
        else:
            x='OK'
            if go:
                with tempfile.TemporaryDirectory() as d:
                    open(d+'/a.nl','w').write(s+'fn main() -> unit { '+''.join(f'work(usize({n}), {"true" if c else "false"}); ' for n,c in ok)+'unit }\n'); e=subprocess.run([N,'--emit-c17-to',d+'/a.c',d+'/a.nl'],capture_output=True,text=True)
                    if e.returncode: x='Cにならない '+e.stderr[:80].split(d)[0]
                    else:
                        e=subprocess.run(f'gcc-14 -w -O1 -fsanitize=address,undefined -fno-sanitize-recover=all {d}/a.c -o {d}/a && {d}/a',shell=True,capture_output=True,text=True,timeout=60); x='OK' if e.returncode==0 else '違う '+e.stderr[:160]
        r.append(x)
    return seed,('悪' if bad else '良')+kind,r
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]); K=sys.argv[3:]
    if os.environ.get('SHOW'): print(text(*gen(a)[1:])); sys.exit()
    c=[collections.Counter() for _ in K]; w=[collections.defaultdict(list) for _ in K]
    with ProcessPoolExecutor(4) as p:
        for s,g,r in p.map(one,((s,K,bool(os.environ.get('RUN'))) for s in range(a,b)),chunksize=64):
            for i,x in enumerate(r): c[i][g,x]+=1; w[i][g,x].append(s)
    for i,N in enumerate(K):
        print(N); [print('  ',z,v,w[i][z][0]) for z,v in c[i].most_common(22)]
        [print('   !!!',z,v[:10]) for z,v in w[i].items() if z[1]=='!!!']
