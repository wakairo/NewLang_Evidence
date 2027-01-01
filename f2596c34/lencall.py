"""lenfuzz.py の関数を呼んで、返った番号で s か t を読む。受理したのに、番号が外へ出る入力があれば '!!!'。
usage: lencall.py 種 本数 NEWLANGC…"""
import sys,subprocess,tempfile,os,collections,itertools
from concurrent.futures import ThreadPoolExecutor
import lenfuzz as F
S=[(),(0,),(1,),(0,1),(1,0,1),(0,0,0,0),(0,0,1,0,0)]
def bad(kind,py,x,part):
    f=eval('lambda s,t,n,b: '+py,vars(F).copy())
    for s,u,n,b in itertools.product(S,S,(0,1,2,3,5,9),(0,1)):
        try: v=f(s,u,n,b)
        except F.Ret as e: v=e.v
        except (F.Bad,RecursionError): continue
        w=v if kind=='n' else (None if v is None else v[0]) if kind=='o' else v['ab'.index(part)]
        if w is not None and w>=len(s if x=='s' else u): return (s,u,n,b,w)
def one(a):
    ks,seed=a; kind,t,py=F.prog(seed); o=[]
    for x in 'st':
        for part in ('a','b') if kind=='p' else ('',):
            rd=lambda i: f'read(element({x}, {i}))'
            use={'n':f'let i = f(s, t, n, b); {rd("i")}','o':f'match f(s, t, n, b) {{ None => {{ u8(0) }}, Some(i) => {{ {rd("i")} }}, }}','p':f'let r = f(s, t, n, b); let i = r@{part}; {rd("i")}'}[kind]
            with tempfile.NamedTemporaryFile('w',suffix='.nl',delete=False) as q: q.write(t+f'fn g(s: span<read,u8>, t: span<read,u8>, n: usize, b: u8) -> u8 {{ {use} }}\n')
            rc=[subprocess.run([k,'--check',q.name],capture_output=True).returncode for k in ks]; os.unlink(q.name)
            e=bad(kind,py,x,part) if 0 in rc else None; o.append((rc,e))
    return seed,o
if __name__=='__main__':
    s,N=int(sys.argv[1])*10**7,int(sys.argv[2]); ks=sys.argv[3:]; c=collections.Counter()
    with ThreadPoolExecutor(6) as p:
        for seed,o in p.map(one,((ks,s+i) for i in range(N))):
            for rc,e in o:
                c[tuple(rc)]+=1
                if e: print('!!!',seed,rc,e)
    print(dict(c))
