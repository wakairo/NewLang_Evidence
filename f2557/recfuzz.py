# 再帰（A17）の乱数。輪になる関数1〜3個と main を作り、ref の重なり、書いた後の事実、戻り値、呼ぶ側だけの事実を混ぜる。
#   python3 recfuzz.py newlangc 本数 [種]           試作を見る。受理した物を、別の実行器と、生成したC（ASan/UBSan）で動かす
#   python3 recfuzz.py newlangc 本数 [種] --open    道具を確かめる。輪を段に開いた写しで、今の版の受理、実行器、Cの答えを比べる
#   python3 recfuzz.py --model 本数 [種]            見つける力を測る。わざと壊した検査の模型が受理した物から、誤りを何本見つけるか
# 作る時は、模型（壊した物も含む）が「正しい」と信じる所にだけ割り算と添字を置くので、惜しい誤りが多く出る
import sys,random,collections,os,subprocess,tempfile
from concurrent.futures import ProcessPoolExecutor
MAX=2**64-1; TOP=(0,MAX,frozenset())
BUGS=['定義で重なりを見ない','呼んだ後も事実を残す','渡した名前の事実だけを捨てる','read で渡した物は変わらないとする','戻り値は0でないとする','戻り値は渡した添字以下とする','main の渡す添字を定義で使う','くり返しを1周だけ見る','片腕の書込みを忘れる','範囲の中身への書込みを忘れる','main の渡す範囲の長さを定義で使う']
def J(a,b): return (min(a[0],b[0]),max(a[1],b[1]),a[2]&b[2])
class St:            # var: 値の範囲と「どの範囲の長さより小さいか」、pl: 場所の中身、ln: 範囲の長さの下限
    def __init__(s,v,p,l): s.v,s.p,s.l=v,p,l
    def cp(s): return St(dict(s.v),dict(s.p),dict(s.l))
def join(a,b):
    if a is None or b is None: return b if a is None else a
    return St({k:J(a.v[k],b.v[k]) for k in a.v if k in b.v},{k:J(a.p[k],b.p[k]) for k in a.p if k in b.p},{k:min(a.l[k],b.l[k]) for k in a.l})
class Ck:            # 模型の検査。f は関数の情報、bug は壊し方
    def __init__(s,prog,bug): s.P,s.bug=prog,bug
    def may(s,a,b,main):
        if a==b: return True
        if main: return False
        if a[0]==b[0] and a[0] in 'st': return False
        return s.bug!=0
    def store(s,z,P,val,main):
        for Q in list(z.p):
            if Q==P: continue
            if s.bug==9 and (P[0] in 'st')!=(Q[0] in 'st'): continue
            if s.may(P,Q,main): z.p[Q]=J(z.p[Q],val)
        if P[0] not in 'st': z.p[P]=val
    def atom(s,z,a): return (a,a,frozenset()) if isinstance(a,int) else z.v[a]
    def ok(s,z,x):   # 割り算と添字の前提
        if z is None: return True
        inside=lambda P:P[0] not in 'st' or P[1]<z.l[P[0]]     # 場所が範囲の中にある
        if x[0]=='div': return z.v[x[2]][0]>=1
        if x[0]=='read': return inside(x[2])
        if x[0]=='store': return inside(x[1])
        if x[0]=='call': return all(inside(a) for a in x[3]) and all(a[0]=='g' or a[1]<=z.l[a[0]] for a in x[4])
        if x[0]=='at': v=z.v[x[3]]; return x[2] in v[2] or v[1]<z.l[x[2]]
        return True
    def step(s,z,x,F,main,bad):
        if z is None: return None
        k=x[0]
        if not s.ok(z,x): bad.append(x)
        # 仮引数の範囲の要素は、書いた値も確かめた値も今の版が覚えないので、模型も覚えない
        if k=='read' and x[2][0] in 'st': z.v[x[1]]=TOP
        elif k=='read': z.v[x[1]]=z.p.get(x[2],TOP); z.p.setdefault(x[2],TOP)
        elif k=='store': s.store(z,x[1],s.atom(z,x[2]),main)
        elif k=='need': z.l[x[1]]=max(z.l[x[1]],x[2]+1)
        elif k=='div': z.v[x[1]]=(0,9,frozenset())
        elif k=='at': z.v[x[1]]=TOP
        elif k=='call':
            G=s.P['f'][x[2]]; refs,spans,i=x[3],x[4],x[5]
            wr=[a for a,m in zip(refs,G['refs']) if m=='write']; ws=[a for a,m in zip(spans,G['spans']) if m=='write']
            hit=lambda Q:any(s.cover(a,Q,main) for a in wr) or any(s.scover(a,Q,main) for a in ws)
            for Q in list(z.p):
                if s.bug==1: break
                if s.bug==2 and not main and Q not in wr and not any(a[0]==Q[0] for a in ws): continue
                if s.bug==3 and not main and Q in refs and Q not in wr: continue
                if hit(Q): z.p[Q]=TOP
            iv=s.atom(z,i); z.v[x[1]]=(1,MAX,frozenset()) if s.bug==4 else (0,iv[1],iv[2]) if s.bug==5 else TOP
        elif k in('ifnz','iflt','iflen'):
            a,b=z.cp(),z.cp()
            if k=='ifnz':
                lo,hi,f=z.v[x[1]]; a=None if hi==0 else a; b=None if lo>0 else b
                if a: a.v[x[1]]=(max(lo,1),hi,f)
                if b: b.v[x[1]]=(0,0,f)
            elif k=='iflt':
                v=z.v[x[1]]
                if x[2] in v[2] or v[1]<z.l[x[2]]: b=None
                a.v[x[1]]=(v[0],v[1],v[2]|{x[2]}); a.l[x[2]]=max(a.l[x[2]],v[0]+1)
            else:
                if z.l[x[1]]>x[2]: b=None
                a.l[x[1]]=max(a.l[x[1]],x[2]+1)
            a=s.block(a,x[-2],F,main,bad); keep=z
            b=s.block(b,x[-1],F,main,bad)
            if s.bug==8 and b is not None and a is not None: return St({q:w for q,w in b.v.items() if q in z.v},b.p,join(a,b).l)
            r=join(a,b)
            if r is None: return None
            r.v={q:w for q,w in r.v.items() if q in z.v}; return r
        elif k=='loop':
            h=z.cp()
            for n in range(1 if s.bug==7 else 50):
                q=s.block(h.cp(),x[2],F,main,[]); g=join(h,q)
                g=St({v:w for v,w in g.v.items() if v in z.v},{p:(w if w==h.p.get(p) else TOP if n>3 else w) for p,w in g.p.items()},g.l) if g else h
                if g.v==h.v and g.p==h.p and g.l==h.l: break
                h=g
            if s.bug==7: h=z.cp()
            q=s.block(h.cp(),x[2],F,main,bad); r=join(h,q); r.v={v:w for v,w in r.v.items() if v in z.v}; return r
        return z
    def cover(s,a,Q,main): return a==Q or (not main and s.may(a,Q,False) if s.bug!=0 else a==Q)
    def scover(s,a,Q,main):
        if main: return Q[0]=='g' and a[1]<=Q[1]<a[1]+a[2]
        if s.bug==9 and Q[0] not in 'st': return False
        return a[0]==Q[0] or s.bug!=0
    def block(s,z,b,F,main,bad):
        for x in b: z=s.step(z,x,F,main,bad)
        return z
    def start(s,F,iv=TOP,ln=1):
        n=ln if s.bug==10 else 0
        return St({'i':iv if s.bug==6 else TOP},{},{'s':n,'t':n})
    def prog(s):
        bad=[]
        ivs=[x[5] for x in walk(s.P['main']) if x[0]=='call']; iv=(min(ivs),max(ivs),frozenset())
        ln=min(a[2] for x in walk(s.P['main']) if x[0]=='call' for a in x[4])
        for F in s.P['f']: s.block(s.start(F,iv,ln),F['body'],F,False,bad)
        s.block(St({},{('g',c):(v,v,frozenset()) for c,v in enumerate(s.P['g'])},{'g':6}),s.P['main'],None,True,bad)
        return not bad
def walk(b):
    for x in b:
        yield x
        for y in x:
            if isinstance(y,list) and y and isinstance(y[0],tuple) and isinstance(y[0][0],str) and y[0][0] in KIND: yield from walk(y)
KIND={'need','read','store','div','at','call','ifnz','iflt','iflen','loop'}
class Gen:
    def __init__(s,R,bug): s.R=R; s.n=0; s.bug=bug
    def new(s): s.n+=1; return f'v{s.n}'
    def make(s):
        R=s.R; nf=R.choice([1,1,1,2,2,3]); fs=[{'refs':[R.choice(['write','write','read']) for _ in range(2)],'spans':[R.choice(['write','write','read']) for _ in range(2)]} for _ in range(nf)]
        for w in('refs','spans'):       # 渡せる write の物が無くて困らないように、どの関数も1つは write にするか、全部 read にする
            if any('write' in F[w] for F in fs):
                for F in fs:
                    if 'write' not in F[w]: F[w][R.randrange(2)]='write'
        s.P={'f':fs,'g':[R.choice([0,1,2,3,3]) for _ in range(6)],'main':[]}; s.C=Ck(s.P,s.bug)
        if s.bug==6: s.P['main']=[]
        s.mi=R.randint(0,2)
        for j,F in enumerate(fs):
            s.cyc=(j+1)%nf; s.called=False
            z=s.C.start(F,(0,2,frozenset())); pre=[('need',n,R.choice([0,0,1])) for n in 'st' if R.random()<.35]
            for x in pre: z=s.C.step(z,x,F,False,[])
            F['body'],z=s.block(z,F,R.randint(3,7),2,False)
            if not s.called or R.random()<.3: x=s.call(z,F,False,s.cyc); F['body'].append(x); z=s.C.step(z,x,F,False,[])
            F['body'][:0]=pre
            F['ret']=R.choice([v for v in z.v]+[R.randint(0,3)]) if z else 0
        z=St({},{('g',c):(v,v,frozenset()) for c,v in enumerate(s.P['g'])},{'g':6})
        m,z=s.block(z,None,2,1,True); x=s.call(z,None,True,0); m.append(x); z=s.C.step(z,x,None,True,[])
        m2,z=s.block(z,None,R.randint(2,4),1,True); s.P['main']=m+m2; return s.P
    def place(s,z,F,main,w=False):
        R=s.R
        if main: return ('g',R.randrange(6))
        c=[(n,0) for n,m in zip('pq',F['refs']) if m=='write' or not w]+[(n,k) for n,m in zip('st',F['spans']) if m=='write' or not w for k in range(min(2,z.l[n]))]
        return R.choice(c) if c else None
    def call(s,z,F,main,f=None):
        R=s.R; G=s.P['f'][R.randrange(len(s.P['f'])) if f is None else f]; j=s.P['f'].index(G) if f is None else f; refs=[];spans=[]
        for m in G['refs']:
            a=s.place(z,F,main,m=='write') if z else None
            if a is None and not main: a=('p',0) if m=='read' or F['refs'][0]=='write' else ('q',0) if F['refs'][1]=='write' else None
            if refs and R.random()<.3 and (main or m=='read' or refs[0][0] in 'st' or F['refs']['pq'.index(refs[0][0])]=='write') and (m=='read' or refs[0][0] not in 'st' or F['spans']['st'.index(refs[0][0])]=='write'): a=refs[0]   # 同じ物を2つ渡す
            refs.append(a)
        for x,m in enumerate(list(G['spans'])):
            if main: a=('g',R.randint(0,3),R.choice([1,2,2,3]))
            else:
                c=[n for n,w in zip('st',F['spans']) if w=='write' or m=='read']
                n=R.choice(c); a=(n,R.choice([0,0,1]) if z and z.l[n]>=1 else 0)
            spans.append(a)
        i=R.randint(0,2) if main else R.choice([v for v in z.v]+[0,1]) if z else 0
        s.called=True; return ('call',s.new(),j,refs,spans,i)+((R.randint(1,3),) if main else ())
    def block(s,z,F,n,d,main):
        R=s.R; out=[]
        def put(x):
            nonlocal z
            out.append(x); z=s.C.step(z,x,F,main,[])
        for _ in range(n):
            if z is None: break
            k=R.random(); vs=list(z.v); sp=['s','t'] if not main else ['g']
            dv=[v for v in vs if z.v[v][0]>=1]; at=[(q,v) for q in sp for v in vs if s.C.ok(z,('at',None,q,v))]
            if k<.2:
                P=s.place(z,F,main)
                if P: put(('read',s.new(),P))
            elif k<.42:
                P=s.place(z,F,main,True)
                E=[Q for Q in [('s',0),('t',0)] if not main and z.l[Q[0]]>0 and F['spans']['st'.index(Q[0])]=='write']
                if E and R.random()<.5 and any(z.p[Q][0]>=1 for Q in z.p):
                    use=[Q for Q in z.p if z.p[Q][0]>=1]; put(('store',R.choice(E),0)); use=[Q for Q in use if Q in z.p and z.p[Q][0]>=1]
                    if use: v=s.new(); put(('read',v,R.choice(use))); put(('div',s.new(),v))
                elif P: put(('store',P,R.choice(vs) if vs and R.random()<.3 else R.choice([0,0,1,3,9])))
            elif k<.55 and dv: put(('div',s.new(),R.choice(dv)))
            elif k<.65 and at: q,v=R.choice(at); put(('at',s.new(),q,v))
            elif k<.8: 
                if R.random()<.5:       # 0でないと分かる物を作ってから呼ぶ
                    P=s.place(z,F,main,True)
                    if P and P[0] in 'pqg': put(('store',P,R.choice([1,3,9])))
                c=s.call(z,F,main); put(c)
                use=[P for P in z.p if z.p[P][0]>=1 and P[0] in 'pqg']
                if use and R.random()<.6: v=s.new(); put(('read',v,R.choice(use))); put(('div',s.new(),v))
            elif d:
                if k<.92:
                    h=R.choice(['ifnz','iflt','iflen'] if vs else ['iflen'])
                    if h=='iflen' and main: continue
                    head=('ifnz',R.choice(vs)) if h=='ifnz' else ('iflt',R.choice(vs),R.choice(sp)) if h=='iflt' else ('iflen',R.choice(sp),R.randint(0,1))
                    hold={}
                    class T(Ck):
                        def block(q,y,b,F2,m2,bad): hold[len(hold)]=y; return y
                    T(s.P,s.bug).step(z.cp(),head+([],[]),F,main,[])
                    A,_=s.block(hold[0].cp(),F,R.randint(1,4),d-1,main) if hold[0] else ([],None)
                    B,_=s.block(hold[1].cp(),F,R.randint(0,2),d-1,main) if hold[1] else ([],None)
                    if hold[1] is None and hold[0]: B=[('div',s.new(),R.choice(vs))] if vs and h=='ifnz' and R.random()<.5 else []
                    put(head+(A,B))
                else:
                    h=z.cp(); h.p={p:TOP for p in h.p} if s.bug!=7 else h.p
                    A=[]; use=[P for P in h.p if h.p[P][0]>=1 and P[0] in 'pqg']
                    if use and R.random()<.7: v=s.new(); A+=[('read',v,R.choice(use)),('div',s.new(),v)]
                    for x in A: h=s.C.step(h,x,F,main,[])
                    B,_=s.block(h,F,R.randint(1,4),0,main); put(('loop',2,A+B))
        # 事実を使う所を増やす: 読んで割る
        if z is not None and R.random()<.7:
            c=[P for P in z.p if z.p[P][0]>=1 and (P[0] in 'pqg' or z.l[P[0]]>P[1])]
            if c: v=s.new(); put(('read',v,R.choice(c))); put(('div',s.new(),v))
        return out,z
# ---- 書き出し
def pl(P,main=False): return P[0] if P[0] in 'pq' else f'element({P[0]}, usize({P[1]}))'
def at_(a): return f'usize({a})' if isinstance(a,int) else a
def text(b,nm,N,lab):
    o=[]
    for x in b:
        k=x[0]
        if k=='read': o.append(f'let {x[1]} = read({pl(x[2])});')
        elif k=='store': o.append(f'store({pl(x[1])}, {at_(x[2])});')
        elif k=='need': o.append(f'if (usize({x[2]}) < len({x[1]})) {{ unit }} else {{ return usize(0); }};')
        elif k=='div': o.append(f'let {x[1]} = usize(9) / {x[2]};')
        elif k=='at': o.append(f'let {x[1]} = read(element({x[2]}, {x[3]}));')
        elif k=='call':
            sp=[f'subspan({a[0]}, usize({a[1]}), usize({a[2]}))' if a[0]=='g' else a[0] if a[1]==0 else f'subspan({a[0]}, usize(1), len({a[0]}) - usize(1))' for a in x[4]]
            o.append(f"let {x[1]} = {nm(x[2])}({', '.join([pl(a) for a in x[3]]+sp+[at_(x[5]),f'usize({x[6]})' if len(x)>6 else 'm'])});")
        elif k=='loop': L=f'c{id(x)%9973}_{lab[0]}'; lab[0]+=1; o.append(f'loop ({L} = usize(0)) {{ if ({L} < usize({x[1]})) {{ {text(x[2],nm,N,lab)} continue({L} + usize(1)); }} else {{ break unit; }} }};')
        else:
            c={'ifnz':lambda:f'{x[1]} != usize(0)','iflt':lambda:f'{x[1]} < len({x[2]})','iflen':lambda:f'usize({x[2]}) < len({x[1]})'}[k]()
            o.append(f'if ({c}) {{ {text(x[-2],nm,N,lab)} unit }} else {{ {text(x[-1],nm,N,lab)} unit }};')
    return ' '.join(o)
def prints(P,K=None):
    o=[]; lab=[0]
    for k in range(K or 1):
        for j,F in enumerate(P['f']):
            nm=(lambda y:f'f{y}_{k+1}') if K else (lambda y:f'f{y}')
            o.append(f"fn f{j}{f'_{k}' if K else ''}(p: ref<{F['refs'][0]},usize>, q: ref<{F['refs'][1]},usize>, s: span<{F['spans'][0]},usize>, t: span<{F['spans'][1]},usize>, i: usize, n: usize) -> usize {{ if (n == usize(0)) {{ return usize({F.get('base',0)}); }} else {{ unit }}; let m = n - usize(1); {text(F['body'],nm,None,lab)} {at_(F['ret'])} }}")
    if K:
        for j,F in enumerate(P['f']): o.append(f"fn f{j}_{K}(p: ref<{F['refs'][0]},usize>, q: ref<{F['refs'][1]},usize>, s: span<{F['spans'][0]},usize>, t: span<{F['spans'][1]},usize>, i: usize, n: usize) -> usize {{ usize({F.get('base',0)}) }}")
    nm=(lambda y:f'f{y}_0') if K else (lambda y:f'f{y}')
    end=' '.join(f'let e{c} = read(element(g, usize({c}))); assert(e{c} == usize({v}));' for c,v in enumerate(P.get('end',[])))
    o.append(f"fn main() -> unit {{ let a = Array<usize,6>{{{', '.join(f'usize({v})' for v in P['g'])}}}; loan_write(a) {{ |w| let g = array_span(w); {text(P['main'],nm,None,lab)} {end} unit }} }}")
    return '\n'.join(o)+'\n'
# ---- 実行器
class Bad(Exception): pass
class Long(Exception): pass
class Ret(Exception): pass
def execute(P):
    G=list(P['g']); steps=[0]
    def go(b,E):
        for x in b:
            steps[0]+=1
            if steps[0]>60000: raise Long()
            k=x[0]; A=lambda a:a if isinstance(a,int) else E[a]
            def L(Q):
                if Q[0] in 'pq': return E[Q[0]]
                st,ln=E[Q[0]]
                if Q[1]>=ln: raise Bad('範囲の外')
                return st+Q[1]
            if k=='read': E[x[1]]=G[L(x[2])]
            elif k=='store': G[L(x[1])]=A(x[2])
            elif k=='need':
                if x[2]>=E[x[1]][1]: raise Ret()
            elif k=='div':
                if E[x[2]]==0: raise Bad('0で割る')
                E[x[1]]=9//E[x[2]]
            elif k=='at': E[x[1]]=G[L((x[2],E[x[3]]))]
            elif k=='call':
                sp=[]
                for a in x[4]:
                    if a[0]=='g': sp.append((a[1],a[2]))
                    else:
                        st,ln=E[a[0]]
                        if a[1]>ln: raise Bad('範囲が縮まない')
                        sp.append((st+a[1],ln-a[1]))
                F=P['f'][x[2]]; n=x[6] if len(x)>6 else E['n']-1
                if n==0: E[x[1]]=F.get('base',0); [L(a) for a in x[3]]; continue
                D={'p':L(x[3][0]),'q':L(x[3][1]),'s':sp[0],'t':sp[1],'i':A(x[5]),'n':n}
                try: go(F['body'],D); r=F['ret']; E[x[1]]=r if isinstance(r,int) else D[r]
                except Ret: E[x[1]]=0
            elif k=='loop':
                for _ in range(x[1]): go(x[2],E)
            else:
                c=E[x[1]]!=0 if k=='ifnz' else E[x[1]]<E[x[2]][1] if k=='iflt' else x[2]<E[x[1]][1]
                go(x[-2] if c else x[-1],E)
    try: go(P['main'],{'g':(0,6)}); return 'ok',G
    except Bad as e: return 'bad',str(e)
    except Long: return 'long',None
def make(seed,bug=None):
    R=random.Random(seed)
    for _ in range(50):
        b=bug if bug is not None else R.choice([None]+list(range(len(BUGS))))
        P=Gen(R,b).make()
        for F in P['f']: F['base']=R.choice([0,0,3,9])
        if cyclic(P): return P
def cyclic(P): return any(x[0]=='call' for F in P['f'] for x in walk(F['body']))
def cc(k,t,d):
    p=d+'/a.nl'; open(p,'w').write(t); 
    try: q=subprocess.run([k,'--check',p],capture_output=True,text=True,timeout=8)
    except subprocess.TimeoutExpired: return '検査が8秒を超える',''
    if q.returncode: return 'no',q.stderr
    q=subprocess.run([k,p],capture_output=True,text=True)
    if q.returncode: return 'Cにならない',q.stderr
    open(d+'/a.c','w').write(q.stdout)
    q=subprocess.run(['gcc-14','-w','-std=c17','-O0','-fsanitize=address,undefined','-fno-sanitize-recover=all',d+'/a.c','-o',d+'/a'],capture_output=True,text=True)
    if q.returncode: return 'gccが断る',q.stderr
    q=subprocess.run([d+'/a'],capture_output=True,text=True); return ('ok','') if q.returncode==0 else ('動かない',q.stderr)
def one(a):
    k,seed,opened=a; P=make(seed); r,G=execute(P)
    if r=='long': return seed,'長い',None
    if r=='ok': P['end']=G       # 正しく終わる物は、最後の配列の中身も比べる
    with tempfile.TemporaryDirectory() as d: c,m=cc(k,prints(P,3 if opened else None),d)
    M=Ck(P,None).prog()
    if c=='ok': return seed,'誤受理' if r=='bad' else '受理' if M else '受理（模型は断る）',None
    if c=='no':
        code=m[m.find('[')+1:m.find(']')]
        return seed,'模型が誤受理' if M and r=='bad' else ('良を断る ' if M else '断る ')+code,None
    return seed,c,m[:300]
def main():
    if sys.argv[1]=='--model':
        n=int(sys.argv[2]); s0=int(sys.argv[3]) if len(sys.argv)>3 else 1
        with ProcessPoolExecutor(4) as p:
            for b in [None]+list(range(len(BUGS))):
                c=collections.Counter()
                for x in p.map(model,[(b,s0+j*n//40,n//40) for j in range(40)]): c+=x
                print('正しい模型' if b is None else BUGS[b],dict(c),flush=True)
        return
    k=sys.argv[1]; n=int(sys.argv[2]); s0=int(sys.argv[3]) if len(sys.argv)>3 else 1; c=collections.Counter()
    with ProcessPoolExecutor(4) as p:
        for seed,w,m in p.map(one,[(k,s0+j,'--open' in sys.argv) for j in range(n)],chunksize=8):
            c[w]+=1
            if w in('誤受理','模型が誤受理','Cにならない','gccが断る','動かない') and c[w]<4: print('!!!',w,'種',seed,m or '')
    for w,x in c.most_common(): print(x,w)
def model(a):
    b,s0,n=a; c=collections.Counter()
    for s in range(s0,s0+n):
        P=make(s); 
        if Ck(P,b).prog(): c['受理']+=1; c['誤りを見つけた']+=execute(P)[0]=='bad'
    return c
if __name__=='__main__': main()
