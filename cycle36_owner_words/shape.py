import subprocess,os,re,collections
from concurrent.futures import ThreadPoolExecutor
I=open('/home/user/corpus.txt').read().split()
def run(f,n):
    p=subprocess.run(['/home/user/build/fate/newlangc','--check','/home/user/'+f if not f.startswith('/') else f],env={**os.environ,'NOSHAPE':str(n)},capture_output=True,text=True,errors='replace'); m=re.search(r'\[([A-Z0-9-]+)\]: ?(.*)',p.stderr); return p.returncode,(m and (m[1],m[2][:90]))
with ThreadPoolExecutor(8) as e:
    B=[*e.map(lambda f:run(f,0),I)]
    for n in (1,2,4,8,16,31):
        R=[*e.map(lambda f:run(f,n),I)]
        lost=[(f,r[1]) for f,b,r in zip(I,B,R) if b[0]==0 and r[0]]; won=[f for f,b,r in zip(I,B,R) if b[0] and not r[0]]
        print(n,'lost',len(lost),'newly accepted',len(won),'other words',sum(b!=r for b,r in zip(B,R))-len(lost)-len(won)); print('  ',collections.Counter(x[1] for x in lost).most_common(4)); print('  ',[x[0] for x in lost[:3]],won[:6])
