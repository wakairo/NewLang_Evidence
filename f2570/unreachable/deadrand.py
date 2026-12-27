# 事実の失効の漏れの乱数。参照、範囲、積の欄、ローカルの貸出、くり返し、呼出しを通して書き、読んだ値の比較の腕が「来ないと示せた」のに来るかを見る（alive.py）
#   python3 deadrand.py newlangc(計測入り) 開始 終了 [alias]     alias：仮引数どうしが重なる呼出しも作る
import sys,random,collections,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from alive import one
from concurrent.futures import ProcessPoolExecutor
def gen(seed,alias):
    R=random.Random(seed); k=[0]; 
    def nv(): k[0]+=1; return f'v{k[0]}'
    c=lambda: f'u8({R.choice([0,1,1,2,3,5,9])})'
    PL=['a','b','p@x','p@y','q@x','q@y','l','m@x','e0','e1']
    def read(pl):
        if pl=='l': return 'loan_read(l) { |z| read(z) }'
        if pl=='m@x': return 'loan_read(m) { |z| read(z@x) }'
        if pl[0]=='e': return f'read({pl})'
        return f'read({pl})'
    def store(pl,v):
        if pl=='l': return f'loan_write(l) {{ |z| store(z, {v}) }}'
        if pl=='m@x': return f'loan_write(m) {{ |z| store(z@x, {v}) }}'
        return f'store({pl}, {v})'
    def cond(V):
        x=R.choice(V) if V and R.random()<.8 else 'n'; y=R.choice([c(),c(),R.choice(V) if V else 'n'])
        return f'{x} {R.choice(["==","<",">","<=",">=","=="])} {y}'
    def block(V,d,loop=False):
        V=list(V); o=''
        for _ in range(R.randint(2,5)):
            r=R.random()
            if r<.33: x=nv(); o+=f'let {x} = {read(R.choice(PL))}; '; V.append(x)
            elif r<.62: o+=store(R.choice(PL),R.choice([c(),c(),'n']+V[-1:]))+'; '
            elif r<.70: o+=f'{R.choice(["put","putif"])}({R.choice(["a","b","p@x","q@y","e0","e1"])}, {R.choice([c(),"n"])}); '
            elif r<.75: o+=f'store({R.choice("pq")}, P {{ x: {c()}, y: {c()} }}); '
            elif r<.80: x=nv(); o+=f'let {x} = read({R.choice("pq")}); let {x}f = {x}@{R.choice("xy")}; '; V.append(x+'f')
            elif r<.84: x=nv(); o+=f'let {x} = two({", ".join(R.sample(["a","b","p@x","q@x","e0"],2))}); '; V.append(x)
            elif r<.93 and d>0: o+=f'if ({cond(V)}) {{ {block(V,d-1)}unit }} else {{ {block(V,d-1)}unit }}; '
            elif d>0:
                i=nv(); o+=f'loop ({i} = usize(0)) {{ if ({i} < usize(2)) {{ {block(V,d-1)}continue({i} + usize(1)); }} else {{ break unit; }} }}; '
        x=nv(); o+=f'let {x} = {read(R.choice(PL))}; '; V.append(x)
        return o+f'if ({cond(V[-3:])}) {{ let {x}t = u8(1); unit }} else {{ let {x}e = u8(2); unit }}; '
    b=block([],2)
    f=f'''struct P {{ x: u8, y: u8 }}
fn put(r: ref<write,u8>, v: u8) -> unit {{ store(r, v) }}
fn putif(r: ref<write,u8>, v: u8) -> unit {{ if (v < u8(4)) {{ store(r, v) }} else {{ unit }} }}
fn two(r: ref<write,u8>, w: ref<write,u8>) -> u8 {{ store(r, u8(1)); store(w, u8(5)); read(r) }}
fn f(a: ref<write,u8>, b: ref<write,u8>, p: ref<write,P>, q: ref<write,P>, s: span<write,u8>, i: usize, j: usize, n: u8) -> unit {{ if (i < len(s) && j < len(s)) {{ let e0 = element(s, i); let e1 = element(s, j); let l = u8(1); let m = P {{ x: u8(2), y: u8(3) }}; {b}unit }} else {{ unit }} }}
'''
    calls=[('a1','b1','p1','q1',0,1)]
    if alias: calls=[R.choice([('a1','a1','p1','q1',0,1),('a1','b1','p1','p1',0,1),('p1@x','b1','p1','q1',0,1),('a1','q1@y','p1','q1',0,1),('a1','a1','p1','p1',1,1)])]
    calls+=[(*calls[0][:4],1,1)] if alias or R.random()<.5 else []
    body=''.join(f'f({A}, {B}, {P}, {Q}, sp, usize({I}), usize({J}), u8({n})); ' for A,B,P,Q,I,J in calls for n in R.sample([0,1,2,3,5,9],2))
    return f+f'fn main() -> unit {{ let x = u8(1); let y = u8(5); let g = P {{ x: u8(1), y: u8(2) }}; let h = P {{ x: u8(3), y: u8(9) }}; let ar = Array<u8,3>{{u8(0), u8(5), u8(2)}}; loan_write(x) {{ |a1| loan_write(y) {{ |b1| loan_write(g) {{ |p1| loan_write(h) {{ |q1| loan_write(ar) {{ |ap| let sp = array_span(ap); {body}unit }} }} }} }} }} }}\n'
def go(a):
    s,al=a
    try: return s,one(sys.argv[1],gen(s,al))
    except Exception as e: return s,('ERR',repr(e)[:90],[])
if __name__=='__main__':
    al=len(sys.argv)>4; C=collections.Counter(); W=collections.Counter(); bad=[]
    with ProcessPoolExecutor(4) as ex:
        for s,(k,r,o) in ex.map(go,[(s,al) for s in range(int(sys.argv[2]),int(sys.argv[3]))],chunksize=8):
            C[k]+=1; C['def死・call生']+=bool(o)
            if k in('refused','ERR','base','x'): W[k+' '+r[-70:]]+=1
            if k=='!!!': bad.append((len(gen(s,al)),s))
    print(C); print(W.most_common(6)); print(sorted(bad)[:8])
