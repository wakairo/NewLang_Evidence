# 関係のない比較の数と書く順で、判定が入れ替わらないかを乱数で見る（#2554 の条件6）。打切りの拒否だけは許す。
#   python3 limitrand.py 開始 終了 newlangc…    !!! は、足すと受理に変わった物と、打切り以外の診断で断られた物
import sys,random,itertools,subprocess,tempfile,re,collections
from concurrent.futures import ThreadPoolExecutor
P='pqrtuvw'; MAX='usize(18446744073709551615)'
OPS=['read(element(s, a0))','a0 + '+MAX,'usize(3) - a0','a1 - a0','a0 + a1','a0 * usize(3)','len(s) - a0','read(element(s, a1))','len(subspan(s, a0, a1))','usize(5) / a0','usize(1) << a0']
def cond(R,n):
    v=lambda:R.choice([f'a{R.randrange(n)}']*5+['len(s)','usize(0)','usize(1)','usize(7)'])
    k=R.random(); a,b=v(),v()
    while a==b: b=v()
    if a[0]!='a' and b[0]!='a': a='a0'
    return f'{a} {R.choice(["<","<","<=","<=","=="])} {b}' if k<.85 else f'!({a} == {b})'
def text(op,C,n):
    b=f'let e = {op};\n unit'
    for c in C: neg=c[0]=='!'; c=c[2:-1] if neg else c; b=f'if ({c}) {{ unit }} else {{ {b} }}' if neg else f'if ({c}) {{ {b} }} else {{ unit }}'
    return f'fn f(s: span<read,u8>, {", ".join(x+": usize" for x in [f"a{i}" for i in range(n)]+list(P))}) -> unit {{ {b} }}\nfn main() -> unit {{ unit }}\n'
def chk(k,t):
    with tempfile.NamedTemporaryFile('w',suffix='.nl') as f:
        f.write(t); f.flush(); q=subprocess.run([k,'--check',f.name],capture_output=True,text=True); m=re.search(r'\[([\w-]+)\]',q.stderr); return 'OK' if not q.returncode else 'CRASH' if q.returncode<0 else m[1]
N=[f'{x} <= {y}' for x,y in itertools.permutations(P,2)]
def one(seed):
    R=random.Random(seed); n=R.choice([2,3,4,5,6]); C=[cond(R,n) for _ in range(R.randint(1,7))]
    if R.random()<.5: # 通らない腕：鎖
        n=max(n,4); C=[f'a{i} {R.choice(["<=","<="," <"])} a{i+1}'.replace('  ',' ') for i in range(n-1)]+[f'a{n-1} < {R.choice(["usize(1)","a0","a1"])}']+C[:R.randint(0,2)]
    op=R.choice(OPS); V=[C]
    D=C[:]; R.shuffle(D); V.append(D)
    for m in(6,20,30,42): D=C+R.sample(N,m); (R.shuffle(D) if R.random()<.5 else None); V.append(D)
    return seed,[[chk(k,text(op,D,n)) for D in V] for k in K],[text(op,D,n) for D in V]
if __name__=='__main__':
    a,b=map(int,sys.argv[1:3]); K=sys.argv[3:]; T=[collections.Counter() for _ in K]
    with ThreadPoolExecutor(4) as ex:
        for seed,r,ts in ex.map(one,range(a,b)):
            for k,(c,v) in enumerate(zip(T,r)):
                for x in v: c['OK' if x=='OK' else 'LIMIT' if x=='PROOF-SEARCH-LIMIT' else 'CRASH' if x=='CRASH' else '拒否']+=1
                w={x=='OK' for x in v if x!='PROOF-SEARCH-LIMIT'}
                if len(w)>1:
                    c['!!!']+=1
                    if c['!!!']<=6: print('!!!',seed,K[k].split('/')[-2:],v); open(f'/tmp/w/lr{seed}-{k}.nl','w').write(ts[next(i for i in range(6) if (v[i]=='OK')!=(v[0]=='OK') )])
                if 'PROOF-SEARCH-LIMIT' in v and 'OK' in v: c['打切りで失う']+=1
    for k,c in zip(K,T): print(k,dict(c))
