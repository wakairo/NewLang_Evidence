# integer_guard.c の守り2か所（doubts を足して探し直す）を外すと答えが変わるプログラムの乱数。doubtguard.patch を当てた版の場所を EVC に入れる。環境変数 GF が linear_follows、GC が linear_contradicts の守りを外す
#   EVC=… python3 doubtrand.py 開始 終了
import random,sys,os,subprocess,collections
from concurrent.futures import ThreadPoolExecutor
def gen(s):
    R=random.Random(s); b=''; V=[]; 
    def dv(i):
        k=R.choice([2,2,3,4]); z=R.choice([0,0,0,1]); u=R.choice(['m','n'])
        return f'let v{i} = if ({R.choice("cd")}) {{ usize({z}) }} else {{ let q = {u} / usize({k}); if ({u} <= usize({k*(z+1)-1})) {{ q }} else {{ return usize(0); }} }}; '
    N=R.randint(2,5)
    for i in range(N):
        if i==0 or R.random()<.25: b+=dv(i)
        else:
            x,y=R.choice(V),R.choice(V); e=R.choice([x,x,f'{x} + {y}',f'{x} / usize(2)',f'{x} % usize(3)',f'{x} + usize(1)'])
            pre=R.choice(['','','',f'if ({x} <= {y}) {{ unit }} else {{ return usize(0); }}; '])
            f=R.choice(['usize(0)','usize(0)','usize(1)',y]); g=[f'{pre}let z = {e}; z',f]; R.shuffle(g)
            c=R.choice(['c','d',f'{x} < k',f'k < {y}','m < n'])
            b+=f'let v{i} = if ({c}) {{ {g[0]} }} else {{ {g[1]} }}; '
        V.append(f'v{i}')
    b+='let q0 = usize(b); let w = loan_read(q0) { |z| read(z) }; '
    x=R.choice(V[-2:]); cond=R.choice([f'usize({R.randint(1,3)}) <= {x}',f'usize({R.randint(0,2)}) < {x}',f'{R.choice(V)} < {x}',f'{R.choice(V)} + usize(1) <= {x}'])
    goal=R.choice(['if (k <= w) { usize(255) - k } else { usize(0) }','if (k < w) { usize(254) - k } else { usize(0) }','let t = w + usize(1); t',f'if ({x} <= w) {{ usize(255) - {x} }} else {{ usize(0) }}'])
    return f'fn f(n: usize, m: usize, k: usize, c: bool, d: bool, b: u8) -> usize {{ {b}if ({cond}) {{ {goal} }} else {{ usize(0) }} }}\nfn main() -> unit {{ unit }}\n'
def run(t,e={}):
    q=subprocess.run([os.environ['EVC'],'--check','/dev/stdin'],input=t,capture_output=True,text=True,env={**os.environ,**e}); return ('OK' if not q.returncode else q.stderr.split('[')[-1].split(']')[0])
def one(s):
    t=gen(s); return s,run(t),run(t,{'GF':'1'}),run(t,{'GC':'1'}),run(t,{'GF':'1','GC':'1'})
if __name__=='__main__':
    C=collections.Counter(); ex1={}
    with ThreadPoolExecutor(4) as ex:
        for s,a,f,c,fc in ex.map(one,range(int(sys.argv[1]),int(sys.argv[2]))):
            C[a]+=1; C['GF差']+=a!=f; C['GC差']+=a!=c; C['F単独の効き']+=c!=fc
            for n,x in(('F',a!=f),('FC',c!=fc)):
                if x: ex1.setdefault(n,[]).append((len(gen(s)),s,a,f,c,fc))
    print(C); 
    for n,v in ex1.items(): print(n,len(v),sorted(v)[:4]); print(gen(sorted(v)[0][1]))
