# 書いていない欄の事実を残す変更（#2569、PR 2577）を狙う乱数。0でないと確かめた欄を、ほかの欄・ほかの要素・写しの書戻し・関数・合流・くり返しの後で割る。Pankの文と、同じ意味のPythonの実行を同時に作る
#   python3 keepfuzz.py 開始 終了 newlangc…     !!! は、受理したのに0で割る入力がある物。本体（重ならない仮引数、i==j を含む）と、main の呼出し（重なる物を含む）の両方で動かす
import sys,random,subprocess,collections,re
from concurrent.futures import ProcessPoolExecutor
import os
DEC=os.environ.get('DEC'); TURNS=4 if DEC else 2   # RUN=1：受理した物をCでも動かし、答えを比べる。DEC=1：読んだ値を減らして書き戻す形を足し、くり返しを4回にする
class Bad(Exception): pass
class Ret(Exception): pass
class Res(Exception): pass
HEAD='''struct Q { u: u8, v: u8 }
struct P { x: u8, y: u8, q: Q }
fn setx(r: ref<write,P>, n: u8) -> unit { store(r@x, n) }
fn sety(r: ref<write,P>, n: u8) -> unit { store(r@y, n) }
fn setu(r: ref<write,P>, n: u8) -> unit { let q = r@q; store(q@u, n) }
fn back(r: ref<write,P>, n: u8) -> unit { let p = read(r); store(r, P { x: p@x, y: n, q: p@q }) }
fn relay(r: ref<write,P>, n: u8) -> unit { if (n < u8(3)) { back(r, n) } else { sety(r, n) } }
fn cross(r: ref<write,P>, t: ref<read,P>) -> unit { store(r@y, read(t@x)) }
fn one(r: ref<write,u8>, n: u8) -> unit { store(r, n) }
'''
P4=['x','y','u','v']
def cp(p): return dict(p)
HF={'setx':lambda r,n:r.update(x=n),'sety':lambda r,n:r.update(y=n),'setu':lambda r,n:r.update(u=n),'back':lambda r,n:r.update(y=n),'relay':lambda r,n:r.update(y=n)}
def gen(seed):
    R=random.Random(seed); k=[0]; HOT=[]
    def nv(): k[0]+=1; return f'v{k[0]}'
    refs=['e0','e1','a','b']
    def fld(r,f,pre):   # ref の文。q の中は、名前を作る
        if f in 'xy': return f'{r}@{f}'
        m=nv(); pre.append(f'let {m} = {r}@q; '); return f'{m}@{f}'
    def num(V):
        V=[z for z in V if z[0]!='p']
        if V and R.random()<.35: x=R.choice(V[-3:]); return x,lambda e:e[x]
        if R.random()<.3: return 'n',lambda e:e['n']
        c=R.choice([0,0,1,1,2,5]) if not DEC else R.choice([1,2,4,5,8,9]); return f'u8({c})',lambda e:c
    def pick(): return R.choice(HOT) if HOT and R.random()<.6 else (R.choice(refs),R.choice(P4))
    def stmts(V,d,m,loop=None):
        V=list(V); T='';L=[]
        for _ in range(m):
            r=R.random(); pre=[]
            if DEC and R.random()<.22:   # 読んで減らして書き戻す
                a,f=pick(); HOT.append((a,f)); t=fld(a,f,pre); x=nv(); o,k2=R.choice([('/',2),('/',2),('%',2),('%',4),('/',1)]); T+=''.join(pre)+f'let {x} = read({t}); store({t}, {x} {o} u8({k2})); '; L+=[('read',x,a,f),('set',a,f,lambda e,x=x,o=o,k2=k2:e[x]//k2 if o=='/' else e[x]%k2)]; V.append(x); continue
            if r<.20:   # 確かめる
                a,f=pick(); HOT.append((a,f)); t=fld(a,f,pre); T+=''.join(pre)+f'if (read({t}) == u8(0)) {{ return u8(0); }} else {{ unit }}; '; L.append(('guard',a,f))
            elif r<.34: # 欄へ書く
                a=R.choice(refs); f=R.choice(P4); v=num(V); t=fld(a,f,pre); T+=''.join(pre)+f'store({t}, {v[0]}); '; L.append(('set',a,f,v[1]))
            elif r<.44: # 関数で書く
                h=R.choice(list(HF)); a=R.choice(refs); v=num(V); T+=f'{h}({a}, {v[0]}); '; L.append(('call',h,a,v[1]))
            elif r<.48:
                a,b=R.sample(refs,2); T+=f'cross({a}, {b}); '; L.append(('cross',a,b))
            elif r<.52:
                a=R.choice(refs); f=R.choice(P4); v=num(V); t=fld(a,f,pre); T+=''.join(pre)+f'one({t}, {v[0]}); '; L.append(('set',a,f,v[1]))
            elif r<.66: # 全体を、写しと新しい値を混ぜて書く。写しは前に読んだ物のこともある
                a=R.choice(refs); old=[z for z in V if z[0]=='p']; 
                if old and R.random()<.4: p=R.choice(old)
                else:
                    p='p'+nv(); src=a if R.random()<.7 else R.choice(refs); T+=f'let {p} = read({src}); '; L.append(('copy',p,src)); V.append(p)
                N=[]; Fs=[]
                for f in 'xy':
                    if R.random()<.65: g=f if R.random()<.85 else 'xy'[f=='x']; N.append(f'{p}@{g}'); Fs.append((f,lambda e,g=g,p=p:e[p][g]))
                    else: v=num([z for z in V if z[0]!='p']); N.append(v[0]); Fs.append((f,v[1]))
                if R.random()<.6: q=f'{p}@q'; Fs+=[('u',lambda e,p=p:e[p]['u']),('v',lambda e,p=p:e[p]['v'])]
                else:
                    v,w=num([]),num([]); q=f'Q {{ u: {v[0]}, v: {w[0]} }}'; Fs+=[('u',v[1]),('v',w[1])]
                T+=f'store({a}, P {{ x: {N[0]}, y: {N[1]}, q: {q} }}); '; L.append(('all',a,Fs,p))
            elif r<.72: x=nv(); a,f=pick(); t=fld(a,f,pre); T+=''.join(pre)+f'let {x} = read({t}); '; L.append(('read',x,a,f)); V.append(x)
            elif r<.76: # 読んだ値で確かめる
                x=nv(); a,f=pick(); HOT.append((a,f)); t=fld(a,f,pre); T+=''.join(pre)+f'let {x} = read({t}); if ({x} < u8(1)) {{ return u8(0); }} else {{ unit }}; '; L+=[('read',x,a,f),('gv',x)]; V.append(x)
            elif r<.86 and d>0:
                c,cf=R.choice([('n < u8(2)',lambda e:e['n']<2),('i < j',lambda e:e['i']<e['j']),('i == j',lambda e:e['i']==e['j'])]); A=stmts(V,d-1,R.randint(1,2)); B=stmts(V,d-1,R.randint(0,2)); T+=f'if ({c}) {{ {A[0]}unit }} else {{ {B[0]}unit }}; '; L.append(('if',cf,A[1],B[1]))
            elif r<.95 and d>0:
                i=nv(); A=stmts(V,0,R.randint(1,4)); T+=f'loop ({i} = usize(0)) {{ if ({i} < usize({TURNS})) {{ {A[0]}continue({i} + usize(1)); }} else {{ break unit; }} }}; '; L.append(('loop',A[1]))
            else:
                a,f=pick(); x=nv(); t=fld(a,f,pre); T+=''.join(pre)+f'let {x} = u8(10) / read({t}); '; L.append(('div',a,f))
        return T,L
    T,L=stmts([],1,R.randint(3,7)); D=[]
    for _ in range(R.choice([1,1,2])):
        a,f=pick(); pre=[]; t=fld(a,f,pre); x=nv(); T+=''.join(pre)+f'let {x} = u8(10) / read({t}); '; L.append(('div',a,f))
    src=HEAD+f'fn f(s: span<write,P>, i: usize, j: usize, a: ref<write,P>, b: ref<write,P>, n: u8) -> u8 {{ if (i < len(s) && j < len(s)) {{ let e0 = element(s, i); let e1 = element(s, j); {T}{{RES}} }} else {{ u8(0) }} }}\n'
    ra,rf=pick(); rpre=[]; rt=fld(ra,rf,rpre); src=src.replace('{RES}',''.join(rpre)+f'read({rt})'); L.append(('res',ra,rf))
    call=None
    if R.random()<.5:
        w=lambda:'P { x: u8(%d), y: u8(%d), q: Q { u: u8(%d), v: u8(%d) } }'%tuple(vals()); W=[]
        def vals(): v=[R.choice([0,1,1,2]) for _ in range(4)]; W.append(v); return v
        aa,bb=R.choice([('g1','g1'),('el','h1'),('g1','el'),('el','el'),('g1','h1')]); i,j,n=R.randint(0,1),R.randint(0,1),R.randint(0,3); ek=R.randint(0,1)
        src+=f'fn main() -> unit {{ let m = Array<P,2>{{{w()}, {w()}}}; let g = {w()}; let h = {w()}; let z = loan_write(m) {{ |mp| loan_write(g) {{ |g1| loan_write(h) {{ |h1| let sp = array_span(mp); let el = element(sp, usize({ek})); f(sp, usize({i}), usize({j}), {aa}, {bb}, u8({n})) }} }} }}; assert(z == u8(EXPECT)); unit }}\n'
        call=(W,aa,bb,i,j,n,ek)
    else: src+='fn main() -> unit { unit }\n'
    return src,L,call
def ev(L,e):
    for s in L:
        k=s[0]
        if k=='guard':
            if e[s[1]][s[2]]==0: raise Ret
        elif k=='gv':
            if e[s[1]]<1: raise Ret
        elif k=='set': e[s[1]][s[2]]=s[3](e)
        elif k=='call': HF[s[1]](e[s[2]],s[3](e))
        elif k=='cross': e[s[1]]['y']=e[s[2]]['x']
        elif k=='copy': e[s[1]]=cp(e[s[2]])
        elif k=='all': v={f:g(e) for f,g in s[2]}; e[s[1]].update(v)
        elif k=='read': e[s[1]]=e[s[2]][s[3]]
        elif k=='if': ev(s[2] if s[1](e) else s[3],e)
        elif k=='loop':
            for _ in range(TURNS): ev(s[1],e)
        elif k=='res': raise Res(e[s[1]][s[2]])
        elif k=='div':
            if e[s[1]][s[2]]==0: raise Bad
def mk(v): return dict(zip(P4,v))
def go(L,m,i,j,a,b,n):
    try: ev(L,{'e0':m[i],'e1':m[j],'a':a,'b':b,'n':n,'i':i,'j':j})
    except Ret: return 0
    except Res as r: return r.args[0]
def bad(seed,L,call):
    R=random.Random(seed^77)
    for t in range(160):
        z=R.choice([.1,.3,.6]); v=lambda:mk([0 if R.random()<z else R.choice([1,2,5,8,255]) for _ in range(4)])
        try: go(L,[v(),v()],t&1,t>>1&1,v(),v(),t>>2&3)
        except Bad: return 'body',t
    if call:
        W,aa,bb,i,j,n,ek=call; m=[mk(W[0]),mk(W[1])]; D={'g1':mk(W[2]),'h1':mk(W[3]),'el':m[ek]}
        try: go(L,m,i,j,D[aa],D[bb],n)
        except Bad: return 'call',0
def expect(L,c):
    W,aa,bb,i,j,n,ek=c; m=[mk(W[0]),mk(W[1])]; D={'g1':mk(W[2]),'h1':mk(W[3]),'el':m[ek]}
    try: return go(L,m,i,j,D[aa],D[bb],n)
    except Bad: return 0
def execute(k,t):   # 受理した物をCにして動かす。main の assert が、模型の答えと比べる
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        open(d+'/a.nl','w').write(t); q=subprocess.run([k,'--emit-c17-to',d+'/a.c',d+'/a.nl'],capture_output=True,text=True)
        if q.returncode: return 'Cにならない '+q.stderr[:90]
        q=subprocess.run(['gcc-14','-w','-std=c17','-O1','-fsanitize=address,undefined','-fno-sanitize-recover=all',d+'/a.c','-o',d+'/x'],capture_output=True,text=True)
        if q.returncode: return '組み立てられない'
        q=subprocess.run([d+'/x'],capture_output=True,text=True); return 'OK' if not q.returncode else '値が違う '+q.stderr[:60]
def one(s):
    t,L,c=gen(s); r=[]
    if c: t=t.replace('EXPECT',str(expect(L,c)))
    for k in sys.argv[3:]:
        q=subprocess.run([k,'--check','/dev/stdin'],input=t,capture_output=True,text=True); m=re.findall(r'\[([\w-]+)\]',q.stderr); r.append('OK' if not q.returncode else 'CRASH' if q.returncode<0 else m[0] if m else 'SYNTAX '+q.stderr[:90])
        if os.environ.get('RUN') and c and r[-1]=='OK': x=execute(k,t); r[-1]='OK' if x=='OK' else 'RUN '+x
    return s,len(t),r,bad(s,L,c)
if __name__=='__main__':
    K=sys.argv[3:]; C=[collections.Counter() for _ in K]; safe=0; W=[]; D=collections.defaultdict(list)
    with ProcessPoolExecutor(4) as ex:
        for s,n,r,b in ex.map(one,range(int(sys.argv[1]),int(sys.argv[2])),chunksize=16):
            safe+=b is None
            for i,x in enumerate(r):
                C[i][x]+=1
                if x=='OK' and b: C[i]['!!!']+=1; W.append((i,n,s,b))
                if i and (x=='OK')!=(r[0]=='OK'): D[i,'増' if x=='OK' else '失',b is None].append((n,s))
    print('壊れる入力が無い物',safe)
    for k,c in zip(K,C): print(k,c.most_common(7),'!!!',c['!!!'])
    for k,v in D.items(): print(k,len(v),sorted(v)[:4])
    for w in sorted(W)[:6]: print(w)
    if W: print(gen(sorted(W)[0][2])[0][len(HEAD):])
