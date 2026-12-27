"""出口、腕、くり返しの合流で、書いていない欄の事実が残らないかを見る乱数（#2569、PR 2577）。
python3 exitfuzz.py 開始 終了 newlangc…   `!!!` は、0で割る入力があるのに受理した物。RUN=1 で、受理した物をCでも動かす。
呼ばれる側 h は `return` をいくつも持ち、出口ごとに違う欄を書くか、違うことを知る。呼ぶ側 f は、その後の欄で割る。
keepfuzz.py が 0a88f9bd の誤受理を見逃した（呼ばれる側に出口の違う形が無かった）ので作った。"""
import random,subprocess,sys,collections,os,tempfile
from concurrent.futures import ProcessPoolExecutor
class Ret(Exception): pass
class Brk(Exception): pass
class Cnt(Exception): pass
class Bad(Exception): pass
HEAD='struct Q { u: u8, v: u8 }\nstruct P { x: u8, y: u8, q: Q }\n'
F=['x','y','u','v']
def gen(seed):
    R=random.Random(seed); k=[0]; kind=R.choice(['unit','u8','opt','u8'])
    hot=R.sample(F,2)
    def nv(): k[0]+=1; return f'v{k[0]}'
    def fld(): return R.choice(hot) if R.random()<.8 else R.choice(F)
    def ref(): return 'r' if R.random()<.75 else 't'
    def num(V,z=.3):
        if V and R.random()<.3: return ('v',R.choice(V))
        if R.random()<.2: return ('v','n')
        return ('c',0 if R.random()<z else R.choice([1,2,3,7]))
    def cond(V):
        x=R.choice(V+['n']); return R.choice([('lt',x,R.choice([1,2,3])),('eq0',x),('ne0',x)])
    def ret(V):
        return ('ret',None if kind=='unit' else num(V,.4) if kind=='u8' else (R.random()<.5 and num(V)))
    def block(V,d,loop,top):
        V=list(V); L=[]
        for _ in range(R.randint(1,5 if top else 3)):
            r=R.random()
            if r<.27: L.append(('set',ref(),fld(),num(V)))
            elif r<.42: x=nv(); L.append(('read',x,ref(),fld())); V.append(x)
            elif r<.54:
                f=fld(); L.append(('back',ref() if R.random()<.2 else 'r',f,num(V),R.random()<.2))
            elif r<.62:  # 読んで、0なら別の欄を書いて出る
                x=nv(); L.append(('read',x,ref(),fld())); V.append(x)
                out=block(V,3,loop,False)[:1]+[ret(V) if not loop or R.random()<.5 else ('brk',)]
                L.append(('if',('ne0',x),[],out) if R.random()<.6 else ('if',('eq0',x),out,[]))
            elif r<.86 and d<3: L.append(('if',cond(V),block(V,d+1,loop,False),block(V,d+1,loop,False)))
            elif r<.93 and d<2 and not loop: L.append(('loop',R.choice([1,2,3]),block(V,d+1,True,False)))
            elif not top and R.random()<.6:
                L.append(ret(V) if not loop or R.random()<.4 else (R.choice(['brk','cnt']),)); break
        return L
    H=block([],0,False,True)
    if not(H and H[-1][0]=='ret'): H.append(ret([]))
    # 呼ぶ側
    B=[]
    for _ in range(R.randint(0,2)): B.append(('g',ref(),fld()))
    B.append(('call',R.random()<.8))
    if R.random()<.3: B.append(('call',R.random()<.8))
    for _ in range(R.randint(0,2)): B.append(R.choice([('set',ref(),fld(),num([])),('g',ref(),fld())]))
    for _ in range(R.randint(1,2)): B.append(('div',ref() if R.random()<.3 else 'r',fld(),R.choice([None,None,0,1,2,3])))
    return R,kind,H,B
def terminates(L): return bool(L) and (L[-1][0] in('ret','brk','cnt') or L[-1][0]=='if' and terminates(L[-1][2]) and terminates(L[-1][3]))
def text(kind,H,B):
    k=[0]
    def e(x): return f'u8({x[1]})' if x[0]=='c' else x[1]
    def at(r,f):
        if f in 'xy': return '',f'{r}@{f}'
        k[0]+=1; return f'let mm{k[0]} = {r}@q; ',f'mm{k[0]}@{f}'
    def ret(v):
        if kind=='unit': return 'unit'
        if kind=='u8': return e(v)
        return f'Option<u8>::Some({e(v)})' if v else 'Option<u8>::None'
    def st(x,i):
        q=x[0]
        if q=='set': a,b=at(x[1],x[2]); return a+f'store({b}, {e(x[3])}); '
        if q=='read': a,b=at(x[2],x[3]); return a+f'let {x[1]} = read({b}); '
        if q=='back':
            k[0]+=1; p=f'p{k[0]}'; o='t' if x[4] else x[1]; g={f:(e(x[3]) if f==x[2] else f'{p}@{f}') for f in 'xy'}
            z=f'{p}@q'; pre=''
            if x[2] in 'uv': pre=f'let {p}q = {p}@q; '; z='Q { '+', '.join(f'{f}: '+(e(x[3]) if f==x[2] else f'{p}q@{f}') for f in 'uv')+' }'
            return f'let {p} = read({o}); {pre}store({x[1]}, P {{ x: {g["x"]}, y: {g["y"]}, q: {z} }}); '
        if q=='if':
            c=x[1]; C=f'{c[1]} < u8({c[2]})' if c[0]=='lt' else f'{c[1]} {"==" if c[0]=="eq0" else "!="} u8(0)'
            return f'if ({C}) {{ {bl(x[2],i)}}} else {{ {bl(x[3],i)}}}; '
        if q=='loop':
            k[0]+=1; j=f'it{k[0]}'; b=''.join(st(y,j) for y in x[2]); return f'loop ({j} = usize(0)) {{ if ({j} < usize({x[1]})) {{ {b}'+('' if terminates(x[2]) else f'continue({j} + usize(1)); ')+'} else { break unit; } }; '
        if q=='ret': return f'return {ret(x[1])}; '
        if q=='brk': return 'break unit; '
        if q=='cnt': return f'continue({i} + usize(1)); '
        if q=='g': a,b=at(x[1],x[2]); return a+f'if (read({b}) == u8(0)) {{ return u8(0); }} else {{ unit }}; '
    def bl(L,i): return ''.join(st(y,i) for y in L)+('' if terminates(L) else 'unit ')
    cut=[]
    for y in H:
        cut.append(y)
        if terminates([y]): break
    T={'unit':'unit','u8':'u8','opt':'Option<u8>'}[kind]; h=''.join(st(y,None) for y in cut)
    s=HEAD+f'fn h(r: ref<write,P>, t: ref<write,P>, n: u8) -> {T} {{ {h}}}\n'; b=''; G=None; n=0
    for x in B:
        if x[0]=='call': n+=1; G=f'g{n}'; b+=f'let {G} = h({"r, t" if x[1] else "t, r"}, n); '
        elif x[0]=='div':
            n+=1; a,c=at(x[1],x[2]); d=f'let z{n} = u8(8) / read({c}); unit'
            if x[3] is None or kind=='unit': b+=a+d.replace('; unit','; ')
            elif kind=='u8': b+=a+(f'if ({G} == u8({x[3]})) {{ {d} }} else {{ unit }}; ' if x[3]<3 else f'if ({G} != u8(0)) {{ {d} }} else {{ unit }}; ')
            else: b+=a+(f'match {G} {{ None => {{ {d} }}, Some(w) => {{ unit }}, }}; ' if x[3]%2 else f'match {G} {{ None => {{ unit }}, Some(w) => {{ {d} }}, }}; ')
        else: b+=st(x,None)
    s+=f'fn f(r: ref<write,P>, t: ref<write,P>, n: u8) -> u8 {{ {b}u8(1) }}\n'
    return s
def run(kind,H,B,r,t,n):
    def e(x,E): return x[1] if x[0]=='c' else E[x[1]]
    def go(L,E,M):
        E=E
        for x in L:
            q=x[0]
            if q=='set': M[x[1]][x[2]]=e(x[3],E)
            elif q=='read': E[x[1]]=M[x[2]][x[3]]
            elif q=='back': o=dict(M['t' if x[4] else x[1]]); o[x[2]]=e(x[3],E); M[x[1]].update(o)
            elif q=='if':
                c=x[1]; v=E[c[1]]; go(x[2] if(v<c[2] if c[0]=='lt' else (v==0)==(c[0]=='eq0')) else x[3],E,M)
            elif q=='loop':
                for _ in range(x[1]):
                    try: go(x[2],E,M)
                    except Cnt: pass
                    except Brk: break
            elif q=='ret': raise Ret(None if kind=='unit' else e(x[1],E) if kind=='u8' else x[1] and (e(x[1],E),))
            else: raise {'brk':Brk,'cnt':Cnt}[q]
    M={'r':r,'t':t}; G=None
    for x in B:
        if x[0]=='call':
            try: go(H,{'n':n},M if x[1] else {'r':t,'t':r}); G=None
            except Ret as g: G=g.args[0]
        elif x[0]=='g':
            if M[x[1]][x[2]]==0: return 0
        elif x[0]=='set': M[x[1]][x[2]]=e(x[3],{'n':n})
        else:
            c=x[3]; on=c is None or kind=='unit' or (kind=='u8' and (G==c if c<3 else G!=0)) or (kind=='opt' and (not G)==bool(c%2))
            if on and M[x[1]][x[2]]==0: raise Bad
    return 1
def one(a):
    seed,K,go=a; R,kind,H,B=gen(seed); s=text(kind,H,B); bad=False; ok=[]
    for t in range(400):
        z=R.choice([.15,.4,.7]); v=lambda:{f:0 if R.random()<z else R.choice([1,2,3,7]) for f in F}
        p,q=v(),v(); n=R.choice([0,1,2,3,7]); i=(dict(p),dict(q),n)
        try: ok.append((i,run(kind,H,B,p,q,n)))
        except Bad: bad=True; break
    # 同じ物を2回渡す呼出し（main から）
    al=''; ab=False
    if seed%3==0:
        v={f:R.choice([0,1,2]) for f in F}; n=R.choice([0,1,2,3]); m=dict(v)
        try: run(kind,H,B,m,m,n)
        except Bad: ab=True
        al=f'let m = {lit(v)}; let z = loan_write(m) {{ |p| f(p, p, u8({n})) }}; '
    r=[]
    for N in K:
        q=subprocess.run([N,'--check','/dev/stdin'],input=s+'fn main() -> unit { '+al+'unit }\n',capture_output=True,text=True)
        if q.returncode: x=q.stderr.split('[')[1].split(']')[0] if '[' in q.stderr else 'crash '+q.stderr[:60]
        elif bad or ab: x='!!!'
        else:
            x='OK'
            if go:
                b=al+''.join(f'let m{j} = {lit(i[0])}; let k{j} = {lit(i[1])}; let z{j} = loan_write(m{j}) {{ |p| loan_write(k{j}) {{ |q| f(p, q, u8({i[2]})) }} }}; assert(z{j} == u8({w})); ' for j,(i,w) in enumerate(R.sample(ok,6)))
                with tempfile.TemporaryDirectory() as d:
                    open(d+'/a.nl','w').write(s+'fn main() -> unit { '+b+'unit }\n'); e=subprocess.run([N,'--emit-c17-to',d+'/a.c',d+'/a.nl'],capture_output=True,text=True)
                    if e.returncode: x='Cにならない '+e.stderr[-150:]
                    else:
                        e=subprocess.run(f'gcc-14 -w -O1 -fsanitize=address,undefined -fno-sanitize-recover=all {d}/a.c -o {d}/a && {d}/a',shell=True,capture_output=True,text=True); x='OK' if e.returncode==0 else '違う '+e.stderr[:120]
        r.append(x)
    return seed,bad or ab,r
def lit(v): return 'P { x: u8(%d), y: u8(%d), q: Q { u: u8(%d), v: u8(%d) } }'%tuple(v[f] for f in F)
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]); K=sys.argv[3:]
    if os.environ.get('SHOW'): print(text(*gen(a)[1:])); sys.exit()
    c=[collections.Counter() for _ in K]; w=[collections.defaultdict(list) for _ in K]
    with ProcessPoolExecutor(4) as p:
        for s,bad,r in p.map(one,((s,K,bool(os.environ.get('RUN'))) for s in range(a,b)),chunksize=64):
            for i,x in enumerate(r): z=('悪' if bad else '良',x); c[i][z]+=1; w[i][z].append(s)
    for i,N in enumerate(K):
        print(N); [print('  ',z,v,w[i][z][0]) for z,v in c[i].most_common(10)]
        [print('   !!!',v[:10]) for z,v in w[i].items() if z[1]=='!!!']
