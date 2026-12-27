# 事実が食い違う所（計算から決まる範囲と、比較の向き）を狙う乱数。Pankの文と、同じ意味のPythonの実行を同時に作り、受理した物を多くの入力で動かして前提の違反を探す（PR 2566 の aa256ea8）
#   python3 contrary.py 開始 終了 newlangc…     !!! は、受理したのに前提が破れる入力がある物
import sys,random,subprocess,collections,re
from concurrent.futures import ProcessPoolExecutor
class Bad(Exception): pass
class Ret(Exception): pass
class Stop(Exception): pass
IN=[0,1,2,3,4,7,8,15,16,17,31,64,127,128,200,254,255]
def op(o,a,b):
    if o in'/%':
        if b==0: raise Bad
        return a//b if o=='/' else a%b
    if o=='>>': return a>>b
    v=a+b if o=='+' else a-b if o=='-' else a*b
    if not 0<=v<256: raise Bad
    return v
CMP={'<':lambda a,b:a<b,'<=':lambda a,b:a<=b,'>':lambda a,b:a>b,'>=':lambda a,b:a>=b,'==':lambda a,b:a==b,'!=':lambda a,b:a!=b}
def gen(seed):
    R=random.Random(seed); n=[0]
    def nv(): n[0]+=1; return f'v{n[0]}'
    def atom(V):
        if R.random()<.75: x=R.choice(V[-4:] if R.random()<.6 else V); return x,(lambda e:e[x])
        k=R.choice([0,1,1,2,3,8,16,255]); return f'u8({k})',(lambda e:k)
    def safe(V):   # いつも前提の成り立つ計算。範囲は計算から決まる
        x=R.choice(V); k=R.choice([1,2,3,8,16,64,128]); s=R.randint(0,7); o=R.choice(['/','%','/','%','>>'])
        if o=='>>': return f'{x} >> usize({s})',lambda e:e[x]>>s
        return f'{x} {o} u8({k})',lambda e:op(o,e[x],k)
    def risky(V):
        a,b=atom(V),atom(V); o=R.choice('//%%--+'); return f'{a[0]} {o} {b[0]}',lambda e:op(o,a[1](e),b[1](e))
    def cond(V):
        x=R.choice(V[-4:]); b=atom(V); o=R.choice(list(CMP)); return f'{x} {o} {b[0]}',lambda e:CMP[o](e[x],b[1](e))
    def seq(V,d,fn,top=False):
        V=list(V); L=[]; T=''
        for _ in range(R.randint(1,3)+2*top):
            r=R.random(); x=nv()
            if r<.34: t,f=safe(V); T+=f'let {x} = {t}; '; L.append(('let',x,f)); V.append(x)
            elif r<.46: t,f=risky(V); T+=f'let {x} = {t}; '; L.append(('let',x,f)); V.append(x)
            elif r<.56 and fn:
                g=R.choice(fn); a,b=atom(V),atom(V); T+=f'let {x} = {g[0]}({a[0]}, {b[0]}); '; L.append(('call',x,g[1],a[1],b[1])); V.append(x)
            elif r<.60: t,f=cond(V); T+=f'assert({t}); '; L.append(('assert',f))
            elif r<.66:
                t,f=atom(V); T+=f'loan_write(l) {{ |z| store(z, {t}) }}; let {x} = loan_read(l) {{ |z| read(z) }}; '; L.append(('set',x,f)); V.append(x)
            elif d>0 and r<.9:
                c,cf=cond(V); a=seq(V,d-1,fn); b=seq(V,d-1,fn)
                ends=[]
                for q in(a,b):
                    if R.random()<.25: u,uf=atom(q[2]); ends.append((q[0]+f'return {u};',q[1]+[('ret',uf)]))
                    else: u,uf=R.choice([atom,safe])(q[2]); ends.append((q[0]+u,q[1]+[('let',x,uf)]))
                if all(e[1][-1][0]=='ret' for e in ends): u,uf=atom(V); ends[1]=(u,[('let',x,uf)])
                T+=f'let {x} = if ({c}) {{ {ends[0][0]} }} else {{ {ends[1][0]} }}; '; L.append(('if',cf,ends[0][1],ends[1][1])); V.append(x)
            elif d>0:
                i=nv(); s,sf=atom(V); k=R.choice([1,1,2,3]); lim=atom(V); q=seq(V+[i],0,fn); u,uf=atom(q[2])
                T+=f'let {x} = loop ({i} = {s}) {{ {q[0]}if ({i} < {lim[0]}) {{ if ({i} < u8({255-k+R.choice([0,0,0,1])})) {{ continue({i} + u8({k})); }} else {{ break {u}; }} }} else {{ break {u}; }} }}; '
                bound=int(re.search(r'u8\((\d+)\)\) \{ continue\('+i,T).group(1)); L.append(('loop',x,i,sf,lim[1],bound,k,q[1],uf)); V.append(x)
        return T,L,V
    fn=[]; src=''
    for j in range(R.randint(0,2)):
        T,L,V=seq(['x','y'],1,fn); u,uf=atom(V); src+=f'fn g{j}(x: u8, y: u8) -> u8 {{ let l = u8(1); {T}{u} }}\n'; fn=fn+[(f'g{j}',L+[('ret',uf)])]
    T,L,V=seq(['x','y'],2,fn,True); r=risky(V); src+=f'fn f(x: u8, y: u8) -> u8 {{ let l = u8(1); {T}{r[0]} }}\n'
    main=''
    for i in range(R.randint(0,3)): main+=f'let r{i} = f(u8({R.choice(IN)}), u8({R.choice(IN)})); '
    return src+f'fn main() -> unit {{ {main}unit }}\n',L+[('ret',r[1])]
def ev(L,e):
    for s in L:
        k=s[0]
        if k=='let': e[s[1]]=s[2](e)
        elif k=='ret': raise Ret(s[1](e))
        elif k=='call': e[s[1]]=run(s[2],s[3](e),s[4](e))
        elif k=='assert':
            if not s[1](e): raise Stop
        elif k=='set': e['l']=s[2](e); e[s[1]]=e['l']
        elif k=='if': ev(s[2] if s[1](e) else s[3],e)
        elif k=='loop':
            _,x,i,sf,lim,bound,step,body,uf=s; e[i]=sf(e)
            while True:
                ev(body,e)
                if e[i]<lim(e) and e[i]<bound: e[i]=op('+',e[i],step)
                else: e[x]=uf(e); break
def run(L,x,y):
    try: ev(L,{'x':x,'y':y,'l':1})
    except Ret as r: return r.args[0]
def bad(L):
    for x in IN:
        for y in IN:
            try: run(L,x,y)
            except Stop: pass
            except Bad: return x,y
def one(s):
    t,L=gen(s); r=[]
    for k in sys.argv[3:]:
        q=subprocess.run([k,'--check','/dev/stdin'],input=t,capture_output=True,text=True); m=re.findall(r'\[([\w-]+)\]',q.stderr); r.append('OK' if not q.returncode else 'CRASH' if q.returncode<0 else m[0] if m else 'SYNTAX '+q.stderr[:90])
    return s,len(t),r,bad(L)
if __name__=='__main__':
    K=sys.argv[3:]; C=[collections.Counter() for _ in K]; safe=0; W=[]; D=collections.defaultdict(list)
    with ProcessPoolExecutor(4) as ex:
        for s,n,r,b in ex.map(one,range(int(sys.argv[1]),int(sys.argv[2])),chunksize=16):
            safe+=b is None
            for i,x in enumerate(r):
                C[i][x]+=1
                if x=='OK' and b: C[i]['!!!']+=1; W.append((n,s,i,b))
                if i and (x=='OK')!=(r[0]=='OK'): D[i,'増' if x=='OK' else '失',b is None].append((n,s))
    print('壊れる入力が無い物',safe)
    for k,c in zip(K,C): print(k,c.most_common(6),'!!!',c['!!!'])
    for k,v in D.items(): print(k,len(v),sorted(v)[:4])
    for w in sorted(W)[:6]: print(w)
    if W: print(gen(sorted(W)[0][1])[0])
