# 要素と欄の ref を関数へ渡す乱数のプログラム（#2556）。答えは、全部の入力で動かす小さな模型が決める（0で割れば危険）。
#   python3 elemrand.py 開始 終了 newlangc… [--run] [--plain]     危険なのに受理したら !!!。--run は受理した物を動かし、値を模型と比べる
import sys,random,subprocess,tempfile,re,collections,itertools,os
from concurrent.futures import ProcessPoolExecutor
D='struct Q { x: u8, y: u8 }\nstruct P { a: u8, b: u8, q: Q }\n'
F={'P':[('a','u'),('b','u'),('q','Q')],'Q':[('x','u'),('y','u')],'u':[]}; TY={'P':'P','Q':'Q','u':'u8'}
class Zero(Exception): pass
class Ret(Exception): pass
class Gen:
    def __init__(g,seed,plain=False):
        g.plain=plain
        g.r=random.Random(seed); g.fn=[]; g.n=0
        for k in range(g.r.randint(1,3)): g.fn.append(g.func(k))
        g.top()
    def new(g,p='v'): g.n+=1; return f'{p}{g.n}'
    def func(g,k):
        r=g.r; ps=[(g.new('r'),r.choice('PPPQuu'),r.random()<.75) for _ in range(r.choice((1,2,2,2,3)))]
        if r.random()<.2: ps.insert(r.randint(0,len(ps)),(g.new('s'),'S',True))
        env={'refs':[(n,t,w) for n,t,w in ps if t!='S'],'vals':[('n',)],'spans':[n for n,t,w in ps if t=='S'],'k':k,'last':None}
        return ps,g.block(env,r.randint(2,6),0)
    def val(g,env):
        r=g.r; x=r.random()
        if x<.65 or not env['vals']: return ('c',r.choice((0,0,1,3,5,9)))
        v=r.choice(env['vals'])[0]; return r.choice((('v',v),('v',v),('d',v,r.choice((2,3))),('m',v,r.choice((2,4)))))
    def refu(g,env,w,out,want='u'):
        # 欄を下って、欲しい型の ref を作る。途中の名前は let で出す
        r=g.r; c=[x for x in env['refs'] if (x[2] or not w) and (x[1]==want or want in('u',) or want=='Q' and x[1]=='P')]
        if not c: return None
        n,t,acc=r.choice(c)
        while t!=want or False:
            f,ft=r.choice([z for z in F[t] if z[1]==want or z[1]=='Q' and want=='u'])
            if ft==want: 
                if want=='u' and r.random()<.7: return ('f',n,f)
            m=g.new('p'); out.append(('ref',m,('f',n,f))); n,t=m,ft
            env['refs'].append((m,ft,acc))
        return ('n',n)
    def block(g,env,size,depth):
        r=g.r; out=[]
        for _ in range(size):
            x=r.random()
            if x<.28:
                R=g.refu(env,1,out)
                if R: v=g.val(env); out.append(('store' if r.random()<.85 else 'replace',R,v)); env['last']=(R,v) if v[0]=='c' and v[1] else env['last']
            elif x<.40:
                R=env['last'][0] if env['last'] and r.random()<.6 else g.refu(env,0,out)
                if R: v=g.new(); out.append(('read',v,R)); env['vals'].append((v,))
            elif x<.58:
                if env['last'] and r.random()<.75: out.append(('use',env['last'][0]))
                else:
                    v=[q for q in env['vals'] if q[0]!='n']
                    if v: out.append(('usev',r.choice(v)[0],r.random()<.6))
            elif x<.66:
                t=r.choice('PQ'); R=g.refu(env,1,out,t)
                if R: out.append(('whole',R,t,[r.choice((0,1,5)) for _ in range(4 if t=='P' else 2)]))
            elif x<.70:
                a,b=g.refu(env,1,out),g.refu(env,1,out)
                if a and b and a!=b: out.append(('swap',a,b))
            elif x<.84 and env['k']>0:
                k=r.randrange(env['k']); a=[]
                for n,t,w in g.fn[k][0]:
                    if t=='S': a.append(('n',r.choice(env['spans'])) if env['spans'] else None)
                    else: a.append(g.refu(env,w,out,t))
                if None not in a: out.append(('call',g.new(),k,a,g.val(env)))
            elif x<.90 and env['spans']:
                e=g.new('e'); s=r.choice(env['spans']); inner=dict(env,refs=env['refs']+[(e,'P',True)],vals=list(env['vals']))
                out.append(('elem',e,s,r.randint(0,3),g.block(inner,r.randint(1,3),depth+1)))
            elif depth<2:
                c=r.choice((('c',),('cmp',r.choice(env['vals'])[0],r.choice((0,1,5))) if env['vals'] else ('c',)))
                k=r.random(); sub=lambda n:g.block(dict(env,refs=list(env['refs']),vals=list(env['vals'])),n,depth+1)
                if k<.55: out.append(('if',c,sub(r.randint(1,3)),sub(r.randint(0,2))))
                elif k<.75: out.append(('ret',c,sub(r.randint(0,2))))
                elif depth==0: out.append(('loop',g.new('k'),r.randint(1,3),sub(r.randint(1,3))))
        return out
    def top(g):
        r=g.r; g.place=r.choice(('local','local','span','heap')); g.init=[[r.choice((0,1,5)) for _ in range(4)] for _ in range(4)]
        g.cond=r.choice(('any','any','less')); refs=[('e1','P',True),('e2','P',True)]+([('e3','P',True)] if r.random()<.5 else [])
        g.k3=r.randint(0,3); env={'refs':refs,'vals':[('n',)],'spans':[] if g.plain else ['s'],'k':len(g.fn),'last':None}; g.has3=len(refs)==3
        b=g.block(env,r.randint(2,6),0)
        if not any(s[0]=='call' for s in b):
            for _ in range(4):
                b+= [s for s in g.block(env,3,1)]
                if any(s[0]=='call' for s in b): break
        if g.has3 and r.random()<.5: # 定数の添字の要素は値を覚える。どれか分からない要素への書き込みと呼出しが、それを消すか
            b=[]; env['vals']=[('n',)]; env['refs']=[(f'e{k}','P',True) for k in(1,2,3)]; R=('f','e3',r.choice('ab'))
            for _ in range(r.randint(1,2)):
                b.append(('store',R,('c',5))); mid=[]
                for _ in range(20):
                    mid=g.block(dict(env,refs=[('e1','P',True),('e2','P',True)],last=None,vals=list(env['vals'])),2,1)
                    if any(s[0]=='call' for s in mid) or r.random()<.1: break
                b+=mid+[('use',R)]
        g.body=b
    # --- Pank ---
    def R(g,x): return x[1] if x[0]=='n' else f'{x[1]}@{x[2]}'
    def V(g,v): return f'u8({v[1]})' if v[0]=='c' else v[1] if v[0]=='v' else f'{{ {v[1]} {"/" if v[0]=="d" else "%"} u8({v[2]}) }}'
    def pk(g,b,lp=0):
        o=[]
        for s in b:
            k=s[0]
            if k=='store': o.append(f'store({g.R(s[1])},{g.V(s[2])});')
            elif k=='replace': g.n+=1; o.append(f'let o{g.n}=replace({g.R(s[1])},{g.V(s[2])});')
            elif k=='read': o.append(f'let {s[1]}=read({g.R(s[2])});')
            elif k=='ref': o.append(f'let {s[1]}={g.R(s[2])};')
            elif k=='use': g.n+=1; o.append(f'let t{g.n}=read({g.R(s[1])}); let d{g.n}=u8(100) / t{g.n};')
            elif k=='usev': g.n+=1; o.append(f'if ({s[1]} == u8(0)) {{ unit }} else {{ let d{g.n}=u8(100) / {s[1]}; unit }};' if s[2] else f'let d{g.n}=u8(100) / {s[1]};')
            elif k=='whole': c=s[3]; q='Q{x:u8(%d),y:u8(%d)}'%tuple(c[-2:]); o.append(f'store({g.R(s[1])},{q if s[2]=="Q" else "P{a:u8(%d),b:u8(%d),q:%s}"%(c[0],c[1],q)});')
            elif k=='swap': o.append(f'swap({g.R(s[1])},{g.R(s[2])});')
            elif k=='call': o.append(f'let {s[1]}=f{s[2]}({",".join(g.R(a) for a in s[3])},c,{g.V(s[4])});')
            elif k=='elem': o.append(f'if (usize({s[3]}) < len({s[2]})) {{ let {s[1]}=element({s[2]},usize({s[3]})); {g.pk(s[4])} unit }} else {{ unit }};')
            else:
                c='c' if s[1][0]=='c' else f'{s[1][1]} == u8({s[1][2]})' if s[1][0]=='cmp' else ''
                if k=='if': o.append(f'if ({c}) {{ {g.pk(s[2])} unit }} else {{ {g.pk(s[3])} unit }};')
                elif k=='ret': o.append(f'if ({c}) {{ {g.pk(s[2])} return u8(7); }} else {{ unit }};')
                elif k=='loop': g.n+=1; o.append(f'let l{g.n}=loop ({s[1]}=usize(0)) {{ if ({s[1]} < usize({s[2]})) {{ {g.pk(s[3])} continue({s[1]} + usize(1)); }} else {{ break unit; }} }};')
        return ' '.join(o)
    def source(g,main='unit'):
        if g.plain: return g.source_plain(main)
        g.n=1000; t=D
        for k,(ps,b) in enumerate(g.fn): t+=f'fn f{k}('+', '.join(f'{n}: '+('span<write,P>' if ty=='S' else f'ref<{"write" if w else "read"},{TY[ty]}>') for n,ty,w in ps)+f', c: bool, n: u8)->u8 {{ {g.pk(b)} u8(3) }}\n'
        cond='i < len(s) && j < len(s)' if g.cond=='any' else 'i < j && j < len(s)'; P=lambda c:'P{a:u8(%d),b:u8(%d),q:Q{x:u8(%d),y:u8(%d)}}'%tuple(c)
        hasret='return u8(7)' in g.pk(g.body); pl='span' if hasret else g.place
        body=lambda:f'if ({cond}) {{ let e1=element(s,i); let e2=element(s,j); '+(f'if (usize({g.k3}) < len(s)) {{ let e3=element(s,usize({g.k3})); {g.pk(g.body)} u8(3) }} else {{ u8(4) }}' if g.has3 else g.pk(g.body)+' u8(3)')+' } else { u8(4) }'
        A='i: usize, j: usize, c: bool, n: u8'
        if pl=='span': t+=f'fn at(s: span<write,P>, {A})->u8 {{ {body()} }}\n'; ins='at(array_span(w),i,j,c,n)'
        else: ins='let s=array_span(w); '+body()
        if g.place=='heap': t+=f'fn go({A})->u8 {{ match try_heap_array<P>(usize(4)) {{ None => {{ u8(9) }}, Some(h) => {{ let z0=loan_write(h){{|w| let s=array_span(w); if (usize(3) < len(s)) {{ '+' '.join(f'store(element(s,usize({k})),{P(c)});' for k,c in enumerate(g.init))+f' unit }} else {{ unit }}}}; let r=loan_write(h){{|w| {ins}}}; release_heap(h); r }}, }} }}\n'
        else: t+=f'fn go({A})->u8 {{ let t=Array<P,4>{{{",".join(map(P,g.init))}}}; let r=loan_write(t){{|w| {ins}}}; let v=u8(0); r }}\n'
        return t+f'fn main()->unit {{ {main} }}\n'
    def source_plain(g,main):
        # 要素でない、ふつうの局所の積。e3 は e1 と同じ物のことがある（PR 2563 が共通の道に触れた所）
        g.n=1000; t=D; g.has3=True; al=g.k3==0
        for k,(ps,b) in enumerate(g.fn):
            if any(ty=='S' for _,ty,_ in ps): b=[]
            t+=f'fn f{k}('+', '.join(f'{n}: '+('span<write,P>' if ty=='S' else f'ref<{"write" if w else "read"},{TY[ty]}>') for n,ty,w in ps)+f', c: bool, n: u8)->u8 {{ {g.pk(b)} u8(3) }}\n'
        P=lambda c:'P{a:u8(%d),b:u8(%d),q:Q{x:u8(%d),y:u8(%d)}}'%tuple(c); x=g.pk(g.body)
        t+=f'fn at(e1: ref<write,P>, e2: ref<write,P>, e3: ref<write,P>, c: bool, n: u8)->u8 {{ {x} u8(3) }}\n'
        t+=f'fn go(c: bool, n: u8)->u8 {{ let x0={P(g.init[0])}; let x1={P(g.init[1])}; let x2={P(g.init[2])}; loan_write(x0){{|e1| loan_write(x1){{|e2| loan_write(x{0 if al else 2}){{|e3| '+(x+' u8(3)' if 'return' not in x and g.init[3][0] else 'at(e1,e2,e3,c,n)')+f'}}}}}} }}\n'
        return t+f'fn main()->unit {{ {main} }}\n'
    # --- 模型。場所は (要素, 欄の位置)。値は長さ4の列 ---
    OFF={'P':{'a':0,'b':1,'q':2},'Q':{'x':0,'y':1}}
    def run(g,b,env,mem,c):
        def loc(x):
            p,t=env[x[1]]
            if x[0]=='n': return p,t
            return (p[0],p[1]+g.OFF[t][x[2]]),dict(F[t])[x[2]]
        ev=lambda v:v[1] if v[0]=='c' else env[v[1]] if v[0]=='v' else env[v[1]]//v[2] if v[0]=='d' else env[v[1]]%v[2]
        for s in b:
            k=s[0]
            if k in('store','replace'): p,_=loc(s[1]); mem[p[0]][p[1]]=ev(s[2])
            elif k=='read': p,_=loc(s[2]); env[s[1]]=mem[p[0]][p[1]]
            elif k=='ref': env[s[1]]=loc(s[2])
            elif k=='use':
                p,_=loc(s[1])
                if not mem[p[0]][p[1]]: raise Zero
            elif k=='usev':
                if not env[s[1]] and not s[2]: raise Zero
            elif k=='whole': p,_=loc(s[1]); mem[p[0]][p[1]:p[1]+len(s[3])]=s[3]
            elif k=='swap': p,_=loc(s[1]); q,_=loc(s[2]); mem[p[0]][p[1]],mem[q[0]][q[1]]=mem[q[0]][q[1]],mem[p[0]][p[1]]
            elif k=='call':
                ps,fb=g.fn[s[2]]; e={'n':ev(s[4])}
                for (n,t,w),a in zip(ps,s[3]): e[n]=env[a[1]] if t=='S' else loc(a)
                env[s[1]]=3
                try: g.run(fb,e,mem,c)
                except Ret: env[s[1]]=7
            elif k=='elem': g.run(s[4],{**env,s[1]:((s[3],0),'P')},mem,c)
            elif k=='loop':
                for _ in range(s[2]): g.run(s[3],dict(env),mem,c)
            else:
                t=c if s[1][0]=='c' else env[s[1][1]]==s[1][2]
                if k=='if': g.run(s[2] if t else s[3],dict(env),mem,c)
                elif t: g.run(s[2],dict(env),mem,c); raise Ret
    def go(g,i,j,c,n):
        if g.plain: i,j=0,1
        if not g.plain and g.cond=='less' and not i<j: return 4
        mem=[list(x) for x in g.init]; env={'e1':((i,0),'P'),'e2':((j,0),'P'),'e3':((g.k3 if not g.plain else 2 if g.k3 else 0,0),'P'),'s':'s','n':n}
        try: g.run(g.body,env,mem,c)
        except Ret: g.mem=mem; return 7
        g.mem=mem; return 3
    def bad(g):
        for i,j,c,n in itertools.product(range(4),range(4),(False,True),(0,1,5,9,200)):
            try: g.go(i,j,c,n)
            except Zero: return (i,j,c,n)
        # 定義だけでも、書き手が別の値で呼べる物ではないので、ここでは go だけを見る
        return None
PLAIN='--plain' in sys.argv
def check(k,t,d):
    open(d+'/i.nl','w').write(t)
    try: q=subprocess.run([k,'--check',d+'/i.nl'],capture_output=True,text=True,timeout=60)
    except subprocess.TimeoutExpired: return 'TIMEOUT'
    m=re.search(r'\((\w+)\)\[([\w-]+)\]',q.stderr); return 'OK' if not q.returncode else ('INTERNAL ' if m and m[1]=='internal' else '')+m[2] if m else 'CRASH'
def one(z):
    seed,ks,go=z; g=Gen(seed,PLAIN); t=g.source(); b=g.bad(); o=[]
    with tempfile.TemporaryDirectory() as d:
        for k in ks: o.append(check(k,t,d))
        x=''
        if go and o[-1]=='OK':
            r=g.r; calls=[(r.randrange(4),r.randrange(4),r.random()<.5,r.choice((0,1,5,200))) for _ in range(3)]
            m=[]
            for i,j,c,n in calls:
                if g.bad() is None: g.go(i,j,c,n) ; m.append(f'let r{len(m)}=go({"" if g.plain else f"usize({i}),usize({j}),"}{str(c).lower()},u8({n})); assert(r{len(m)} == u8({g.go(i,j,c,n)}));')
            t2=g.source(' '.join(m)+' unit')
            if check(ks[-1],t2,d)!='OK': x='呼ぶと断る'
            elif subprocess.run([ks[-1],'--emit-c17-to',d+'/o.c',d+'/i.nl'],capture_output=True).returncode: x='Cにならない（欄の欄）' if re.search(r'let (\w+)=\w+@q;.*\b\1@',t) else '!!! Cにならない'
            else:
                q=subprocess.run(['gcc-14','-std=c17','-w','-O1','-fsanitize=address,undefined','-fno-sanitize-recover=all',d+'/o.c','-o',d+'/o'],capture_output=True,text=True)
                if q.returncode: x='!!! CCFAIL'
                else: q=subprocess.run([d+'/o'],capture_output=True,text=True); x='動いた' if not q.returncode and not q.stderr else '!!! 違う '+q.stderr[:80]
    return seed,b,o,x
if __name__=='__main__':
    go='--run' in sys.argv; A=[a for a in sys.argv[1:] if a[0]!='-']; ks=A[2:]; c=[collections.Counter() for _ in ks]; X=collections.Counter()
    with ProcessPoolExecutor(4) as ex:
        for seed,b,o,x in ex.map(one,((s,ks,go) for s in range(int(A[0]),int(A[1]))),chunksize=16):
            X[x[:8]]+=1
            if '!!!' in x: print(x,seed)
            for k,r in enumerate(o):
                c[k][('危険' if b else '安全'),r]+=1
                if b and r=='OK' or r in('CRASH','TIMEOUT') or r[:8]=='INTERNAL': print('!!!',seed,b,r,ks[k])
    for k,x in zip(ks,c): print(k,[(*a,n) for a,n in x.most_common(16)])
    print(dict(X))
