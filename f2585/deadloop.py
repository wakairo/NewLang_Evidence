# deadfuzz.py の続き。くり返しで運ぶ値の関係から「来ない」と示した腕に、0割りを入れて動かす。くり返しの関係は、まだ証明していない仮の関係を使って調べるので、仮だけで食い違いを作らないかを見る。
#   python3 deadloop.py newlangc 開始 終了 [main]    main を渡すと、元のプログラムを main も受けるかを数える
import sys,os,re,random,collections,tempfile
from concurrent.futures import ProcessPoolExecutor
from deadfuzz import ck,Z
def gen(s):
    R=random.Random(s); V=['i','j','k'][:R.choice([2,3,3])]; q=[0]
    def nm(): q[0]+=1; return f'w{q[0]}'
    init={v:R.choice(['usize(0)','usize(0)','n','m','usize(1)','usize(3)']) for v in V}
    def cmp(xs): return f'{R.choice(xs)} {R.choice(["<","<=",">",">=","==","!="])} {R.choice(xs+["n","m","usize(0)","usize(1)","usize(2)"])}'
    def step(v):   # (前に要る束縛, 値)
        r=R.random(); w=nm(); o=R.choice([x for x in V if x!=v]+['n','m'])
        if r<.35: return '',v
        if r<.65: return f'let {w} = if ({v} < {R.choice(["n","m","usize(9)",o])}) {{ {v} + usize(1) }} else {{ {R.choice([v,v,"usize(0)",o])} }}; ',w
        if r<.85: return f'let {w} = if (usize(0) < {v}) {{ {v} - usize(1) }} else {{ {R.choice([v,o])} }}; ',w
        return '',o
    def cont(): 
        b='';a=[]
        for v in V: x,y=step(v); b+=x; a.append(y)
        return b+f't = t; '.replace('t = t; ','')+f'continue({", ".join(a+["t - usize(1)"])});'
    def body(d,xs):
        if d==0: return cont()
        r=R.random()
        if r<.3: w=nm(); a=R.choice(xs); return f'let {w} = if ({a} < usize(20)) {{ {a} + usize({R.choice([1,2])}) }} else {{ {R.choice(xs)} }}; '+body(d-1,xs+[w])
        if r<.75: return f'if ({cmp(xs)}) {{ {body(d-1,xs)} }} else {{ {body(d-1,xs)} }}'
        return f'if ({cmp(xs)}) {{ unit }} else {{ unit }}; '+body(d-1,xs)
    B=body(R.choice([1,2,2,3]),V); r=R.choice(V)
    post=' '.join(f'if ({R.choice(["r","r","n","m"])} {R.choice(["<",">","==","<=",">="])} {R.choice(["n","m","usize(0)","usize(3)"])}) {{ unit }} else {{ unit }};' for _ in range(2))
    f=f'fn f(n: usize, m: usize) -> unit {{ let r = loop ({", ".join(f"{v} = {init[v]}" for v in V)}, t = usize(12)) {{ if (t == usize(0)) {{ break {r}; }} else {{ if ({cmp(V)}) {{ {B} }} else {{ break {R.choice(V)}; }} }} }}; {post} unit }}\n'
    return f+'fn row(a: usize) -> unit { loop (b = usize(0)) { if (b < usize(6)) { f(a, b); continue(b + usize(1)); } else { break unit; } } }\nfn main() -> unit { loop (a = usize(0)) { if (a < usize(6)) { row(a); continue(a + usize(1)); } else { break unit; } } }\n'
def go(a):
    k,s,M=a; t=gen(s); c=collections.Counter(); bad=[]
    with tempfile.TemporaryDirectory() as d:
        if ck(k,t,d,0): return s,collections.Counter({'元を断る':1}),bad
        if M and ck(M,t,d,0): c['元をmainは断る']+=1
        r=ck(k,t,d,1); c[f'元の動き {r}']+=1
        if r!=0: bad.append((s,'元',r))
        e=t.index('fn main')
        for p in [x.end() for x in re.finditer(r'(?:if \([^{}]*\)|else) \{ ',t) if x.start()<e and t[x.end():x.end()+5]!='break']:
            u=t[:p]+Z+t[p:]; c['腕']+=1
            if ck(k,u,d,0): continue
            c['来ないとした腕']+=1; r=ck(k,u,d,1); c[f'動かした答え {r}']+=1
            if r!=0: bad.append((s,p,r))
    return s,c,bad
if __name__=='__main__':
    k,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); M=sys.argv[4] if len(sys.argv)>4 else ''; c=collections.Counter()
    with ProcessPoolExecutor(4) as ex:
        for s,x,bad in ex.map(go,[(k,s,M) for s in range(a,b)],chunksize=8):
            c+=x
            for y in bad: print('!!!',*y,flush=True)
    print(k,a,b,dict(c))
