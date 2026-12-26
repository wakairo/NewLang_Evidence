# 割り算、余り、定数を、腕の合流とくり返しを通して添字に使う小さい関数の乱数。1つ目が受理して、ほかが断る物を数える（#2554）。
#   python3 joindiv.py 開始 終了 mainのnewlangc 候補のnewlangc…
import sys,random,subprocess,tempfile,re,collections
from concurrent.futures import ThreadPoolExecutor
def expr(R,V):
    a=R.choice(V); k=R.random(); d=f'usize({R.choice([1,2,2,2,3,4,8])})'
    if k<.45: return f'{a} / {d}'
    if k<.6: return f'{a} % {R.choice([d,"len(s)"])}'
    if k<.7: return a
    if k<.8: return f'usize({R.choice([0,0,1,2,3,5])}) / {d}'
    if k<.9: return f'usize({R.choice([0,0,1,2])})'
    return f'{a} - usize(1)'
def gen(seed):
    R=random.Random(seed); m=R.choice([0,0,1,2,3,7]); V=['len(s)','len(s)','n','n']; b=f'if (usize({m}) < len(s)) {{ unit }} else {{ return usize(0); }}; '
    if R.random()<.5: b+=f'if (n {R.choice(["<","<="])} len(s)) {{ unit }} else {{ return usize(0); }}; '
    if R.random()<.3: b+='if (usize(0) < n) { unit } else { return usize(0); }; '
    for i in range(R.randint(1,4)):
        x=f'v{i}'; k=R.random()
        if k<.4: b+=f'let {x} = {expr(R,V)}; '
        elif k<.8:
            c=R.choice(['c','d',f'{R.choice(V)} < {R.choice(V)}']); g=R.choice(['','',f'if ({R.choice(V)} < {R.choice(V)}) {{ unit }} else {{ return usize(1); }}; ']); b+=f'let {x} = if ({c}) {{ {expr(R,V)} }} else {{ {g}let y = {expr(R,V)}; y }}; '
        else: b+=f'let {x} = loop (i = {expr(R,V)}) {{ if (c) {{ break i; }} else {{ unit }}; if (usize(0) < i) {{ continue({R.choice(["i / usize(2)","i - usize(1)"])}); }} else {{ break {R.choice(["i",expr(R,V)])}; }} }}; '
        V+=[x]*3
    b+=f'let e = read(element(s, v{i})); v{i}'
    return f'fn f(s: span<read,u8>, n: usize, c: bool, d: bool) -> usize {{ {b} }}\nfn main() -> unit {{ unit }}\n'
def chk(k,t):
    with tempfile.NamedTemporaryFile('w',suffix='.nl') as f:
        f.write(t); f.flush(); q=subprocess.run([k,'--check',f.name],capture_output=True,text=True); m=re.search(r'\[([\w-]+)\]',q.stderr); return 'OK' if not q.returncode else 'CRASH' if q.returncode<0 else m[1]
if __name__=='__main__':
    a,b=map(int,sys.argv[1:3]); K=sys.argv[3:]; T=[collections.Counter() for _ in K]; L={}
    with ThreadPoolExecutor(4) as ex:
        for s,r in ex.map(lambda s:(s,[chk(k,gen(s)) for k in K]),range(a,b)):
            for k,(c,x) in enumerate(zip(T,r)):
                c[x]+=1
                if k and x!=r[0] and 'OK' in(x,r[0]): c['!!! 失った' if r[0]=='OK' else '!!! 増えた']+=1; L.setdefault((k,r[0]=='OK'),[]).append((len(gen(s)),s,x))
    for k,c in zip(K,T): print(k,dict(c.most_common(8)))
    for (k,lost),v in L.items(): print(K[k].split('/')[-2:],'失った' if lost else '増えた',len(v),sorted(v)[:3]); print(gen(sorted(v)[0][1]))
