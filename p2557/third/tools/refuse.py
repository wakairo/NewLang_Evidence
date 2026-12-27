import subprocess,sys,re
from concurrent.futures import ThreadPoolExecutor
n=sys.argv[1]; fs=[l.strip() for l in sys.stdin]
def run(f):
    try: p=subprocess.run([n,'--check',f],capture_output=True,text=True,timeout=60)
    except subprocess.TimeoutExpired: return f,'TIMEOUT'
    return f,(None if p.returncode==0 else (p.stderr+p.stdout).strip().splitlines()[0][:230] if (p.stderr+p.stdout).strip() else 'rc%d'%p.returncode)
bad=0
with ThreadPoolExecutor(4) as x:
    for f,r in x.map(run,fs):
        if r: bad+=1; print(r if f in r else f+': '+r)
print(f'refused {bad}/{len(fs)}')
