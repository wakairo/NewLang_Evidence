"""要約で決める呼出し（#2596、段C）の乱数。python3 toldfuzz.py newlangc 本数 種 [基準のnewlangc]
呼ばれる関数（書く、入れ替える、条件、くり返し、早い戻り、最小・最大）と、呼出しの前に分かった事実を、呼出しの後に使う関数。
同じ木をPythonで動かし、桁あふれ、引き過ぎ、範囲外、0割りが起きる入力があるのに受理したら !!!。基準は断るのに通った数、基準だけが通す数も数える"""
import sys,random,subprocess,tempfile,collections
from concurrent.futures import ProcessPoolExecutor
M=2**64-1
D='struct P { i: usize, j: usize }\nstruct Q { p: P, k: usize }\nsum V { A(usize), B, }\n'
SIG='a: ref<write,Q>, b: ref<write,P>, d: span<write,usize>, v: ref<write,V>, n: usize, m: usize, c: bool'
L=['api','apj','ak','bi','bj']
class Bad(Exception): pass
class Ret(Exception): pass
class G:
    def __init__(s,r): s.r=r; s.c=0
    def new(s,p='x'): s.c+=1; return f'{p}{s.c}'
    # 場所を読む/書く文。場所は 'api' など、'e0' は d の0番、'v' は直和の中身
    def ref(s,l):
        if l[0]=='a' and l[1]=='p': t=s.new('t'); return f'let {t} = a@p; ',f'{t}@{l[2]}'
        return '',('a@k' if l=='ak' else 'b@'+l[1])
    def atom(s,vs):
        k=s.r.random()
        if k<.35 and vs: return ('v',s.r.choice(vs))
        return ('v',s.r.choice('nm')) if k<.75 else ('k',s.r.choice([0,1,2,5,9]))
    def tx(s,a): return a[1] if a[0]=='v' else f'usize({a[1]})'
    def cond(s,vs):
        if s.r.random()<.2: return ('c',)
        return ('cmp',s.r.choice(['<','<=','==','>','>=','!=']),s.atom(vs),s.atom(vs))
    def ct(s,c): return 'c' if c[0]=='c' else f'{s.tx(c[2])} {c[1]} {s.tx(c[3])}'
    def stmts(s,vs,depth,n,fs,risk):
        out=[]; vs=list(vs)
        for _ in range(n):
            k=s.r.random()
            if k<.22: out.append(('store',s.r.choice(L),s.atom(vs)))
            elif k<.32: x=s.new(); out.append(('read',x,s.r.choice(L))); vs.append(x)
            elif k<.38: p=s.r.choice(['b','ap']); out.append(('swap',p))
            elif k<.44: out.append(('elem',s.r.choice([0,1]),s.atom(vs)))
            elif k<.49: out.append(('setv',s.atom(vs) if s.r.random()<.6 else None))
            elif k<.54: x=s.new(); out.append(('getv',x)); vs.append(x)
            elif k<.58: x=s.new(); out.append(('gete',x,s.r.choice([0,1]))); vs.append(x)
            elif k<.63: x=s.new(); out.append(('mm',x,s.r.choice('<>'),s.atom(vs),s.atom(vs))); vs.append(x)
            elif k<.74 and depth: out.append(('if',s.cond(vs),s.stmts(vs,depth-1,s.r.randint(1,2),fs,risk),s.stmts(vs,depth-1,s.r.randint(0,1),fs,risk)))
            elif k<.79 and depth: out.append(('loop',s.r.choice([1,2,3]),s.stmts(vs,0,1,fs,False)))
            elif k<.84 and depth: out.append(('ret',s.cond(vs),s.atom(vs)))
            elif k<.97 and fs: x=s.new(); out.append(('call',x,s.r.choice(fs),s.r.choice(['b','b','ap']) ,s.atom(vs),s.atom(vs),s.r.choice(['c','true','false']))); vs.append(x)
            elif risk: x=s.new(); out.append(('sub',x,s.atom(vs),s.atom(vs)))
        return out
    def user(s,fs):
        """事実を1つ作り、呼び、読み直して使う"""
        o=s.stmts([],1,s.r.randint(0,2),fs,False); vs=[]
        for _ in range(2): x=s.new(); o.append(('read',x,s.r.choice(L))); vs.append(x)
        l1,l2=[q[2] for q in o[-2:]]; y,z,w=s.new(),s.new(),s.new()
        ap=s.r.choice(['b','b','ap'])
        call=[('call',w,s.r.choice(fs),ap,s.atom(vs),s.atom(vs),s.r.choice(['c','true','false'])) for _ in range(1)]
        use=s.r.choice(['re','res','resk','resd','bound'])
        if use=='re': body=call+[('read',y,l1),('read',z,l2),('sub',s.new(),('v',z),('v',y))]; g=('cmp',s.r.choice(['<','<=']),('v',vs[0]),('v',vs[1]))
        elif use=='res': body=call+[('sub',s.new(),*s.r.sample([('v',w),s.r.choice([call[0][4],call[0][5]])],2))]; g=s.cond(vs)
        elif use=='resk': body=call+[('add',s.new(),('v',w))]; g=('cmp','<',s.r.choice([call[0][4],call[0][5]]),('k',9))
        elif use=='resd': body=call+[('div',s.new(),('v',w))]; g=('cmp','<',('k',0),s.r.choice([call[0][4],call[0][5]]))
        else: body=[('read',y,l1)]+call+[('read',z,l1),('add',s.new(),('v',z))]; g=('cmp','<',('v',y),('k',9)); body,g=body[1:],('cmp','<',('v',vs[0]),('k',9)); body=[('read',z,l1) if q[0]=='read' else q for q in body]
        o.append(('if',g,body,[]))
        return o
    def text(s,o,un='unit'):
        t=''
        for q in o:
            k=q[0]
            if k=='store': p,l=s.ref(q[1]); t+=p+f'store({l}, {s.tx(q[2])}); '
            elif k=='read': p,l=s.ref(q[2]); t+=p+f'let {q[1]} = read({l}); '
            elif k=='swap':
                if q[1]=='b': t+='swap(b@i, b@j); '
                else: x=s.new('t'); t+=f'let {x} = a@p; swap({x}@i, {x}@j); '
            elif k=='elem': t+=f'if (usize({q[1]}) < len(d)) {{ store(element(d, usize({q[1]})), {s.tx(q[2])}); }} else {{ unit }}; '
            elif k=='gete': t+=f'let {q[1]} = if (usize({q[2]}) < len(d)) {{ read(element(d, usize({q[2]}))) }} else {{ usize(0) }}; '
            elif k=='setv': t+='store(v, V::B); ' if q[1] is None else f'store(v, V::A({s.tx(q[1])})); '
            elif k=='getv': t+=f'let {q[1]} = match v {{ A(w0) => {{ read(w0) }}, B => {{ usize(3) }}, }}; '
            elif k=='mm': t+=f'let {q[1]} = if ({s.tx(q[3])} {q[2]} {s.tx(q[4])}) {{ {s.tx(q[3])} }} else {{ {s.tx(q[4])} }}; '
            elif k=='if': t+=f'if ({s.ct(q[1])}) {{ {s.text(q[2])}unit }} else {{ {s.text(q[3])}unit }}; '
            elif k=='loop': i=s.new('i'); t+=f'loop ({i} = usize(0)) {{ if ({i} >= usize({q[1]})) {{ break unit; }} else {{ unit }}; {s.text(q[2])}continue({i} + usize(1)); }}; '
            elif k=='ret': t+=f'if ({s.ct(q[1])}) {{ return {s.tx(q[2])}; }} else {{ unit }}; '
            elif k=='call':
                if q[3]=='b': t+=f'let {q[1]} = f{q[2]}(a, b, d, v, {s.tx(q[4])}, {s.tx(q[5])}, {q[6]}); '
                else: x=s.new('t'); t+=f'let {x} = a@p; let {q[1]} = g{q[2]}({x}, b, d, v, {s.tx(q[4])}, {s.tx(q[5])}, {q[6]}); '
            elif k=='sub': t+=f'let {q[1]} = {s.tx(q[2])} - {s.tx(q[3])}; '
            elif k=='add': t+=f'let {q[1]} = {s.tx(q[2])} + usize(1); '
            elif k=='div': t+=f'let {q[1]} = usize(9) / {s.tx(q[2])}; '
        return t
OPS={'<':lambda a,b:a<b,'<=':lambda a,b:a<=b,'==':lambda a,b:a==b,'>':lambda a,b:a>b,'>=':lambda a,b:a>=b,'!=':lambda a,b:a!=b}
def run(F,o,st,e):
    A=lambda a:e[a[1]] if a[0]=='v' else a[1]
    C=lambda c:e['c'] if c[0]=='c' else OPS[c[1]](A(c[2]),A(c[3]))
    for q in o:
        k=q[0]
        if k=='store': st[e['@'][q[1]]]=A(q[2])
        elif k=='read': e[q[1]]=st[e['@'][q[2]]]
        elif k=='swap':
            x,y=[e['@'][l] for l in(('bi','bj') if q[1]=='b' else('api','apj'))]; st[x],st[y]=st[y],st[x]
        elif k=='elem':
            if q[1]<len(st['d']): st['d'][q[1]]=A(q[2])
        elif k=='gete': e[q[1]]=st['d'][q[2]] if q[2]<len(st['d']) else 0
        elif k=='setv': st['v']=None if q[1] is None else A(q[1])
        elif k=='getv': e[q[1]]=3 if st['v'] is None else st['v']
        elif k=='mm': x,y=A(q[3]),A(q[4]); e[q[1]]=x if OPS[q[2]](x,y) else y
        elif k=='if': run(F,q[2] if C(q[1]) else q[3],st,dict(e))
        elif k=='loop':
            for _ in range(q[1]): run(F,q[2],st,dict(e))
        elif k=='ret':
            if C(q[1]): raise Ret(A(q[2]))
        elif k=='call': e[q[1]]=call(F,('f' if q[3]=='b' else 'g'),q[2],st,e['@'],A(q[4]),A(q[5]),e['c'] if q[6]=='c' else q[6]=='true')
        elif k=='sub':
            if A(q[2])<A(q[3]): raise Bad
            e[q[1]]=A(q[2])-A(q[3])
        elif k=='add':
            if A(q[2])>=M: raise Bad
            e[q[1]]=A(q[2])+1
        elif k=='div':
            if A(q[2])==0: raise Bad
            e[q[1]]=9//A(q[2])
def call(F,kind,i,st,at,n,m,c):
    if kind=='g': return callg(F,i,st,at,n,m,c)
    o,a=F[i]; e={'n':n,'m':m,'c':c,'@':at}
    try: run(F,o,st,e)
    except Ret as x: return x.args[0]
    return e[a[1]] if a[0]=='v' else a[1]
def callg(F,i,st,at,n,m,c):          # g：a の代わりに P だけを受ける（structの欄を渡す形）
    st[at['api']]=n; return min(n,m)
def one(j):
    k,b,seed=j; r=random.Random(seed); g=G(r); F=[]; T=D
    nf=r.randint(1,3)
    for i in range(nf):
        o=g.stmts([],2,r.randint(1,4),list(range(i)),False); vs=[q[1] for q in o if q[0] in('read','getv','gete','mm','call')]; a=g.atom(vs); F.append((o,a))
        T+=f'fn f{i}({SIG}) -> usize {{ {g.text(o)}{g.tx(a)} }}\nfn g{i}(a: ref<write,P>, b: ref<write,P>, d: span<write,usize>, v: ref<write,V>, n: usize, m: usize, c: bool) -> usize {{ store(a@i, n); if (n < m) {{ n }} else {{ m }} }}\n'
    o=g.user(list(range(nf))); F.append((o,('k',0))); T+=f'fn top({SIG}) -> usize {{ {g.text(o)}usize(0) }}\nfn main() -> unit {{ unit }}\n'
    with tempfile.NamedTemporaryFile('w',suffix='.nl') as h:
        h.write(T); h.flush(); q=subprocess.run([k,'--check',h.name],capture_output=True,text=True); z=subprocess.run([b,'--check',h.name],capture_output=True,text=True).returncode if b else None
    at={l:l for l in L}; X=[0,1,2,4,5,8,9,10,M-1,M]; bad=None
    for t in range(400):
        st={l:r.choice(X) for l in L}; st['d']=[r.choice(X) for _ in range(r.choice([0,1,2]))]; st['v']=r.choice([None]+X); s0=repr(st); n,m,c=r.choice(X),r.choice(X),r.random()<.5
        try: call(F,'f',nf,st,at,n,m,c)
        except Bad: bad=(s0,n,m,c); break
    return seed,q.returncode,z,bad,T,q.stderr[:200]
if __name__=='__main__':
    k,N,s=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); b=sys.argv[4] if len(sys.argv)>4 else None; c=collections.Counter()
    import re
    with ProcessPoolExecutor(4) as ex:
        for seed,rc,z,bad,T,e in ex.map(one,[(k,b,s+i) for i in range(N)],chunksize=20):
            key=re.search(r'\[([^\]]+)\]',e)
            if rc==0 and bad: c['!!! 誤受理']+=1; c['!!! 誤受理']<3 and print('!!!',seed,bad,'基準',z,T)
            elif rc==0: c['受理']+=1
            elif bad: c['悪を断る']+=1
            else: c['良を断る '+(key[1] if key else str(rc))]+=1
            if b and rc==0 and z: c['基準は断る']+=1
            if b and rc and not z: c['基準だけ通す']+=1; c['基準だけ通す']<3 and print('失う',seed,e)
    print(dict(c))
