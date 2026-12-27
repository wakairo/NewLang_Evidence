"""生のバイトの操作（#2576）の乱数。 python3 rawrand.py 開始 終了 newlangc…
種が奇数の時は、操作ごとに貸し出す（この時だけ return と、Storage をくり返しの変数で運ぶ形を混ぜる）。4バイトの確保2つ（s, d）に、書く、読む、写すを、if、match、くり返し、return と混ぜる。
模型は全部の入力で動かし、範囲の外と、書いていないバイトの読みを見つける。
`!!!` は、悪い入力があるのに受理した物。 RUN=1 で、受理した物をCで動かして答えを比べる。"""
import random,subprocess,sys,collections,os,tempfile
class Bad(Exception): pass
class Ret(Exception): pass
class Brk(Exception): pass
class Cnt(Exception): pass
INPUTS=[(k,m,c,t) for k in range(4) for m in range(4) for c in (0,1) for t in (0,1,2)]
def gen(R,W=False):
    n=[0]
    def lim(v): return int(v.split('_')[1]) if '_' in v else 4
    def nm(p): n[0]+=1; return p+str(n[0])
    def off(V,ln=1):
        r=R.random()
        if r<.35: return ('c',R.randrange(4 if R.random()<.99 else 5))
        if r<.9 or ln>1: return ('v',R.choice(V))
        return ('a',R.choice(V),R.choice((1,2,3)))
    def block(V,d,loop,q):
        out=[]; V=list(V)
        for _ in range(R.randint(1,4 if d else 6)):
            r=R.random()
            if r<.28: out.append(('w',R.choice('sd'),off(V),R.choice(V+[None,None]),R.randrange(256)))
            elif r<.46: out.append(('r',R.choice('sd'),off(V)))
            elif r<.6:
                l=('c',R.randrange(0,5)) if R.random()<.8 else ('v',R.choice(V)); mx=l[1] if l[0]=='c' else 3
                def o():
                    if R.random()<.75: return ('c',R.randrange(0,5-mx))
                    G=[v for v in V if lim(v)+mx<=5]; return ('v',R.choice(G if G and R.random()<.95 else V)) if G or mx<2 or R.random()<.1 else ('c',0)
                out.append(('cp',R.choice('sd'),o(),R.choice('sd'),o(),l))
            elif r<.66: x=nm('j'); out.append(('let',x,R.choice([('v',R.choice(V)),('g',R.choice(V)),('m',R.choice(V),R.choice((1,2,3))),('get',)]))); V.append(x)
            elif r<.685: q=R.choice((2,3)); x=nm('j')+f'_{q}'; out.append(('let',x,('q',R.choice(V),q))); V.append(x)
            elif r<.70: out.append(('set',R.choice(V)))
            elif r<.72: out.append(('all',R.choice('sd')))
            elif r<.82 and d<3:
                t=R.choice([('b',),('lt',R.choice(V),R.randrange(5)),('eq',R.choice(V),R.choice(V))]); out.append(('if',t,block(V,d+1,loop,q),block(V,d+1,loop,q)))
            elif r<.90 and d<3:
                x=nm('p'); out.append(('match',x,block(V+[x],d+1,loop,q),block(V+[x],d+1,loop,q),block(V,d+1,loop,q)))
            elif r<.97 and d<2 and not loop:
                i=nm('it'); out.append(('loop',i,R.randint(1,4),block(V+[i],d+1,True,q),R.random()<.4))
            elif d and (loop or W) and R.random()<.4:
                out.append(('ret',)) if W and (not loop or R.random()<.3) else out.append((R.choice(('brk','cnt')),)); break
            if out and out[-1][0] in('if','match','loop') and R.random()<.35:
                a=R.choice('sd'); L=[z for z in out[-1][2:] if isinstance(z,list)] if out[-1][0]!='loop' else [out[-1][3]]
                e=lambda: R.choice([('get',),('g',R.choice(['k','m'])),('m',R.choice(['k','m']),R.choice((1,2,3)))])
                for z in L:
                    if z and z[-1][0] in('ret','brk','cnt'): continue
                    if R.random()<.9:
                        y=nm('j'); at=0 if R.random()<.7 else len(z); z[at:at]=[('let',y,e()),('w',a,('v',y),None,R.randrange(256))]
                for _ in range(R.randint(1,3)):
                    y=nm('j'); out.append(('let',y,e())); V.append(y)
                    if R.random()<.7: out.append(('r',a,('v',y)))
        return out
    P=block(['k','m'],0,False,0)
    return [('all',x) for x in 'sd' if R.random()<.45]+P
def text(P,W=False):
    def o(e): return f'usize({e[1]})' if e[0]=='c' else e[1] if e[0]=='v' else f'{{ {e[1]} + usize({e[2]}) }} % usize(4)'
    N=[0]; C={'s':'r1','d':'r2'}; H=[None]; A=[0]   # C：いま確保を持つ名前。H：くり返しで運んでいる名前
    def b(B,L):
        s=''
        for x in B:
            N[0]+=1; z=N[0]; k=x[0]; keep=s; s=''
            if k=='w': s+=f'storage_write_byte({x[1]}, {o(x[2])}, byte(u8({x[4]}))); '
            elif k=='r': s+=f'let v{z} = storage_read_byte({x[1]}, {o(x[2])}); let x{z} = u8(v{z}); mix(acc, x{z}); '
            elif k=='cp': s+=f'copy_raw_bytes({x[1]}, {o(x[2])}, {x[3]}, {o(x[4])}, {o(x[5])}); '
            elif k=='all': s+=' '.join(f'storage_write_byte({x[1]}, usize({i}), byte(u8({z*7%250+i})));' for i in range(4))+' '
            elif k=='let':
                e=x[2]; s+=f'let {x[1]} = '+(e[1] if e[0]=='v' else f'g({e[1]})' if e[0]=='g' else f'{e[1]} % usize({e[2]})' if e[0]=='q' else f'{{ {e[1]} + usize({e[2]}) }} % usize(4)' if e[0]=='m' else 'read(cell) % usize(4)')+'; '
            elif k=='set': s+=f'store(cell, {x[1]}); '
            elif k=='if':
                A[0]+=1; t=x[1]; T='c' if t[0]=='b' else f'{t[1]} < usize({t[2]})' if t[0]=='lt' else f'{t[1]} == {t[2]}'
                s+=f'if ({T}) {{ {b(x[2],L)}}} else {{ {b(x[3],L)}}}; '; A[0]-=1
            elif k=='match': A[0]+=1; s+=f'match t {{ A({x[1]}0) => {{ let {x[1]} = {x[1]}0 % usize(4); {b(x[2],L)}}}, B({x[1]}0) => {{ let {x[1]} = {x[1]}0 % usize(4); {b(x[3],L)}}}, C => {{ {b(x[4],L)}}}, }}; '; A[0]-=1
            elif k=='loop' and W and x[4] and not A[0]:   # Storage をくり返しの変数で運び、break で受け取る
                g='sd'[x[2]%2]; o0=C[g]; C[g]=f'h{z}w'; H[0]=C[g]; T=b(x[3],x[1]); end=x[3] and x[3][-1][0] in('ret','brk','cnt')
                s+=f'let k{z}w = loop ({x[1]} = usize(0), h{z}w = {o0}) {{ if ({x[1]} < usize({x[2]})) {{ {T if end else T[:-5]}'+('' if end else f'continue({x[1]} + usize(1), h{z}w); ')+f'}} else {{ break h{z}w; }} }}; '
                C[g]=f'k{z}w'; H[0]=None
            elif k=='loop': s+=f'loop ({x[1]} = usize(0)) {{ if ({x[1]} < usize({x[2]})) {{ {b(x[3],x[1])[:-5] if not(x[3] and x[3][-1][0] in("ret","brk","cnt")) else b(x[3],x[1])}'+('' if x[3] and x[3][-1][0] in('ret','brk','cnt') else f'continue({x[1]} + usize(1)); ')+'} else { break unit; } }; '
            elif k=='ret': return keep+f'deallocate(a2, {C["d"]}); deallocate(a1, {C["s"]}); return unit; '
            elif k=='brk': return keep+f'break {H[0] or "unit"}; '
            elif k=='cnt': return keep+f'continue({L} + usize(1){", "+H[0] if H[0] else ""}); '
            if W and k in('w','r','cp','all'): s=f'loan_read({C["s"]}) {{ |s| loan_read({C["d"]}) {{ |d| {s}unit }} }}; '
            s=keep+s
        return s+'unit '
    body=b(P,None); L=('','') if W else ('loan_read(r1) { |s| loan_read(r2) { |d| ','} };')
    return f'''struct Counter {{ amount: u32 }}
sum T {{ A(usize), B(usize), C }}
fn g(x: usize) -> usize {{ let y = x % usize(4); {{ y + usize(1) }} % usize(4) }}
fn mix(a: ref<write,u8>, x: u8) -> unit {{ let o = read(a); store(a, {{ o / u8(2) }} + {{ x / u8(2) }}) }}
fn work(acc: ref<write,u8>, cell: ref<write,usize>, k: usize, m: usize, c: bool, t: T) -> unit {{
 if (k < usize(4) && m < usize(4)) {{ unit }} else {{ return unit; }};
 match try_allocate_one<Counter>() {{ None => {{ unit }}, Some(g1) => {{ let OneBacking {{ allocation: a1, raw: r1 }} = g1;
 match try_allocate_one<Counter>() {{ None => {{ deallocate(a1, r1); unit }}, Some(g2) => {{ let OneBacking {{ allocation: a2, raw: r2 }} = g2;
 {L[0]}{body}{L[1] or ';'}
 deallocate(a2, {C['d']}); deallocate(a1, {C['s']}); unit }}, }};
 unit }}, }}
}}
'''
def run(P,k,m,c,t):
    M={'s':[None]*4,'d':[None]*4}; st=[0,0,0]  # acc, cell, 回数
    def o(e,E): return e[1] if e[0]=='c' else E[e[1]] if e[0]=='v' else (E[e[1]]+e[2])%4
    def b(B,E):
        E=dict(E)
        for j,x in enumerate(B):
            q=x[0]
            if q=='w':
                i=o(x[2],E)
                if i>3: raise Bad
                M[x[1]][i]=x[4]
            elif q=='r':
                i=o(x[2],E)
                if i>3 or M[x[1]][i] is None: raise Bad
                st[0]=st[0]//2+M[x[1]][i]//2
            elif q=='cp':
                a,f,l=o(x[2],E),o(x[4],E),o(x[5],E)
                if a+l>4 or f+l>4: raise Bad
                M[x[1]][a:a+l]=list(M[x[3]][f:f+l])
            elif q=='all': M[x[1]][:]=[ALL[id(x)]+i for i in range(4)]
            elif q=='let':
                e=x[2]; E[x[1]]=E[e[1]] if e[0]=='v' else (E[e[1]]+1)%4 if e[0]=='g' else E[e[1]]%e[2] if e[0]=='q' else (E[e[1]]+e[2])%4 if e[0]=='m' else st[1]%4
            elif q=='set': st[1]=E[x[1]]
            elif q=='if':
                z=x[1]; T=c if z[0]=='b' else E[z[1]]<z[2] if z[0]=='lt' else E[z[1]]==E[z[2]]
                b(x[2] if T else x[3],E)
            elif q=='match':
                if t<2: b(x[2+t],{**E,x[1]:(k*3+m+t)%4})
                else: b(x[4],E)
            elif q=='loop':
                i=0
                while i<x[2]:
                    try: b(x[3],{**E,x[1]:i})
                    except Cnt: pass
                    except Brk: break
                    i+=1
            else: raise {'ret':Ret,'brk':Brk,'cnt':Cnt}[q]
    try: b(P,{'k':k,'m':m})
    except Ret: pass
    return st[0]
ALL={}
def number(P):
    N=[0]
    def b(B):
        for x in B:
            N[0]+=1
            if x[0]=='all': ALL[id(x)]=N[0]*7%250
            for y in x[1:]:
                if isinstance(y,list): b(y)
    b(P)
def one(a):
    seed,K,go=a; R=random.Random(seed); W=bool(seed%2); P=gen(R,W); ALL.clear(); number(P); s=text(P,W); ans=[]; bad=None
    for i in INPUTS:
        try: ans.append((i,run(P,*i)))
        except Bad: bad=i; break
    r=[]
    for N in K:
        q=subprocess.run([N,'--check','/dev/stdin'],input=s+'fn main() -> unit { unit }\n',capture_output=True,text=True)
        if q.returncode: x=q.stderr.split('[')[1].split(']')[0] if '[' in q.stderr else 'crash '+q.stderr[:60]
        elif bad: x='!!!'
        else:
            x='OK'
            if go:
                T=lambda k,m,t: f'T::{"AB"[t]}(usize({k*3+m+t}))' if t<2 else 'T::C'
                body=''.join(f'let a{j} = u8(0); let e{j} = usize(0); loan_write(a{j}) {{ |a| loan_write(e{j}) {{ |e| work(a, e, usize({i[0]}), usize({i[1]}), {"true" if i[2] else "false"}, {T(i[0],i[1],i[3])}) }} }}; assert(a{j} == u8({v})); ' for j,(i,v) in enumerate(R.sample(ans,8)))
                d=tempfile.mkdtemp(); open(d+'/a.nl','w').write(s+'fn main() -> unit { '+body+'unit }\n')
                e=subprocess.run([N,'--emit-c17-to',d+'/a.c',d+'/a.nl'],capture_output=True,text=True)
                if e.returncode: x='OKだがCにならない '+e.stderr[:150]
                else:
                    e=subprocess.run(f'gcc-14 -w -O1 -fsanitize=address,undefined -fno-sanitize-recover=all {d}/a.c -o {d}/a && {d}/a',shell=True,capture_output=True,text=True)
                    if e.returncode: x='OKだが違う '+e.stderr[:150]
                subprocess.run(['rm','-r',d])
        r.append(x)
    return seed,bad is not None,r
if __name__=='__main__':
    from multiprocessing import Pool
    a,b=int(sys.argv[1]),int(sys.argv[2]); K=sys.argv[3:]
    if os.environ.get('SHOW'): print(text(gen(random.Random(a),bool(a%2)),bool(a%2))); sys.exit()
    c=[collections.Counter() for _ in K]; w=[collections.defaultdict(list) for _ in K]
    with Pool(4) as p:
        for s,bad,r in p.imap_unordered(one,((s,K,bool(os.environ.get('RUN'))) for s in range(a,b)),32):
            for i,x in enumerate(r):
                k=('悪' if bad else '良',x); c[i][k]+=1; w[i][k].append(s)
    for i,N in enumerate(K):
        print(N); [print('  ',k,v,min(w[i][k])) for k,v in c[i].most_common(14)]
        [print('   !!!',sorted(v)[:12]) for k,v in w[i].items() if '!!!' in k[1]]
