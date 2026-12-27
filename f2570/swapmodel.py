# A10「持ち主の入替え」（#2560、PR 2573 の §3.2c）の文を、くり返し・腕の合流・値の事実・2段の呼出し・別名を含む模型で試す。
#   python3 swapmodel.py 本数 [種]
# 文どおりの検査（read=…）が受理した乱数のプログラムを、成否と分岐と回数を変えて動かし、解放済みの範囲の使用と範囲外を数える。
#   call : 関数の本体を、呼出しごとに実際の place を当てはめて検査する（文の「関数を越える時」を事実にも使う）
#   def  : 本体は定義で一度だけ検査し、値の事実では、仮引数どうしの重なりを考えない（文の「事実」だけを読んだ形）
#   may  : def と同じで、重なりうる place の事実も失う
#   last : call で、範囲を最後の使用まで live と扱う
# 壊した検査：once（二周目を見ない）、arm（片腕の入替えを忘れる）、keep（事実を残す）、fail（try_resize を失敗だけと見る）、nospan（呼ぶ側の範囲を見ない）
import sys,random,collections
R=None
def block(d,spans,ints,refs,fns,n=None):
    out=[]; spans=list(spans); ints=list(ints)
    for _ in range(n or R.randint(1,4)):
        k=R.random(); r=R.choice(refs)
        if k<.13: x=f's{next(C)}'; out.append(('span',x,r)); spans.append(x)
        elif k<.25 and spans: out.append(('use',R.choice(spans)))
        elif k<.37: x=f'n{next(C)}'; out.append(('len',x,r)); ints.append(x)
        elif k<.55 and ints: out.append(('acc',r,R.choice(ints)))
        elif k<.62: out.append(('rep',r,R.randint(0,4)))
        elif k<.72: out.append(('try',r,R.randint(0,4),block(d-1,spans,ints,refs,fns,R.randint(1,2)) if d else [],block(d-1,spans,ints,refs,fns,R.randint(1,2)) if d else []))
        elif d and k<.78 and ints: out.append(('guard',r,R.choice(ints),block(d-1,spans,ints,refs,fns)))
        elif d and k<.85: out.append(('if',block(d-1,spans,ints,refs,fns),block(d-1,spans,ints,refs,fns)))
        elif d and k<.92: out.append(('loop',block(d-1,spans,ints,refs,fns)))
        elif fns:
            f=R.choice(fns); out.append(('call',f,[R.choice(refs),R.choice(refs)],R.choice(spans) if spans and R.random()<.7 else None))
    return out
class No(Exception): pass
def uses(b,x): return any((s[0]=='use' and s[1]==x) or (s[0]=='call' and s[3]==x) or any(isinstance(y,list) and s[0]!='call' and uses(y,x) for y in s) for s in b)
def check(P,mode,bug=''):
    F=P['f']
    def rep(st,p,sp,rest,facts):
        for x,q in sp.items():
            if bug=='nospan' and x.startswith('^'): continue
            if same(p,q) and (mode!='last' or x.startswith('^') or rest(x)): raise No
        if bug=='keep': return facts
        return {(n,q) for n,q in facts if not (p==q or (mode=='may' and same(p,q)))}
    def same(p,q): return p==q or (p[0]=='?' or q[0]=='?')
    def summ(f,seen=()):
        s=set()
        def w(b):
            for t in b:
                if t[0] in('rep','try') and not(bug=='fail' and t[0]=='try'): s.add(t[1])
                if t[0]=='call':
                    for y in summ(t[1]): s.add(t[2][int(y[1])])
                else:
                    for y in t: isinstance(y,list) and w(y)
        w(F[f]); return s
    def run(b,env,sp,facts,after):
        sp=dict(sp); facts=set(facts)
        for i,t in enumerate(b):
            rest=lambda x,i=i: uses(b[i+1:],x) or after(x)
            k=t[0]
            if k=='span': sp[t[1]]=env[t[2]]
            elif k=='len': facts.add((t[1],env[t[2]]))
            elif k=='acc':
                if (t[2],env[t[1]]) not in facts: raise No
            elif k=='rep': facts=rep(None,env[t[1]],sp,rest,facts)
            elif k=='try':
                a=facts if bug=='fail' else rep(None,env[t[1]],sp,lambda x:rest(x) or uses(t[3],x) or uses(t[4],x),facts)
                A=run(t[3],env,sp,a,rest); B=run(t[4],env,sp,facts,rest); facts=A&B
            elif k=='guard': facts&=run(t[3],env,sp,facts|{(t[2],env[t[1]])},rest)
            elif k=='if':
                A=run(t[1],env,sp,facts,rest); B=run(t[2],env,sp,facts,rest); facts=B if bug=='arm' else A&B
            elif k=='loop':
                h=set(facts)
                while 1:
                    o=h&run(t[1],env,sp,h,lambda x:rest(x) or uses(t[1],x)) if bug!='once' else (run(t[1],env,sp,h,rest),h)[1]
                    if o==h: break
                    h=o
                facts=h
            elif k=='call':
                _,f,a,s=t; ps=[env[r] for r in a]
                if mode in('call','last'):
                    e={'p0':ps[0],'p1':ps[1]}; inner={'^'+x:q for x,q in sp.items() if mode!='last' or x.startswith('^') or rest(x)}
                    if s in sp: inner['a']=sp[s]
                    try: out=run(F[f],e,inner,{('^'+n,q) for n,q in facts},lambda x:False)
                    except RecursionError: raise
                    facts={(n[1:],q) for n,q in out if n.startswith('^')}
                else:
                    for y in summ(f): facts=rep(None,ps[int(y[1])],sp,rest,facts)
                    if s in sp and any(same(ps[int(y[1])],sp[s]) for y in summ(f)): raise No
        return facts
    try:
        if mode in('def','may'):
            for f in F: run(F[f],{'p0':'?0','p1':'?1'},{},set(),lambda x:False) if not uses(F[f],'a') else run(F[f],{'p0':'?0','p1':'?1'},{},set(),lambda x:False)
        run(P['main'],{'x':'x','y':'y'},{},set(),lambda x:False); return True
    except No: return False
class Bad(Exception): pass
def execute(P,seed):
    r=random.Random(seed); F=P['f']; H={}; pl={}; cnt=iter(range(10**9)); fuel=[400]
    def new(n): i=next(cnt); H[i]=[n,True]; return i
    for q in 'xy': pl[q]=new(r.randint(0,4))
    def run(b,env,v):
        v=dict(v)
        for t in b:
            fuel[0]-=1
            if fuel[0]<0: return
            k=t[0]
            if k=='span': v[t[1]]=pl[env[t[2]]]
            elif k=='use':
                if t[1] in v and v[t[1]] is not None and not H[v[t[1]]][1]: raise Bad('解放済み '+t[1])
            elif k=='len': v[t[1]]=H[pl[env[t[2]]]][0]
            elif k=='acc':
                if v[t[2]]>H[pl[env[t[1]]]][0]: raise Bad(f'範囲外 {t[1]} {t[2]}')
            elif k=='rep': H[pl[env[t[1]]]][1]=False; pl[env[t[1]]]=new(t[2])
            elif k=='try':
                ok=r.random()<.6
                if ok: H[pl[env[t[1]]]][1]=False; pl[env[t[1]]]=new(t[2])
                run(t[3] if ok else t[4],env,v)
            elif k=='guard':
                if v[t[2]]<=H[pl[env[t[1]]]][0]: run(t[3],env,v)
            elif k=='if': run(t[1] if r.random()<.5 else t[2],env,v)
            elif k=='loop':
                for _ in range(r.randint(0,3)): run(t[1],env,v)
            elif k=='call': run(F[t[1]],{'p0':env[t[2][0]],'p1':env[t[2][1]]},{'a':v.get(t[3]) if t[3] else None})
    run(P['main'],{'x':'x','y':'y'},{})
def gen(s):
    global R,C
    R=random.Random(s); import itertools; C=itertools.count()
    F={}
    for i in range(R.randint(0,2)): F[f'f{i}']=block(1,['a'],[],['p0','p1'],list(F))
    return {'f':F,'main':block(2,[],[],['x','y'],list(F),R.randint(2,6))}
def size(P): return len(repr(P))
if __name__=='__main__':
    N=int(sys.argv[1]); S=int(sys.argv[2]) if len(sys.argv)>2 else 0
    V=[('call',''),('def',''),('may',''),('last','')]+[('call',b) for b in('once','arm','keep','fail','nospan')]
    A=collections.Counter(); B=collections.Counter(); small={}
    for s in range(S,S+N):
        P=gen(s); ok=[v for v in V if check(P,*v)]
        if not ok: continue
        bad=None
        for e in range(40):
            try: execute(P,e)
            except Bad as x: bad=str(x); break
        for v in ok:
            A[v]+=1
            if bad: B[v]+=1; small[v]=min(small.get(v,(9**9,)),(size(P),s,bad))
    for v in V: print(v,'受理',A[v],'壊れた',B[v],small.get(v,''))
    for v in V[:4]:
        if v in small: print(v,gen(small[v][1]))
