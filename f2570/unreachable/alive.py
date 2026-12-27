# 「来ないと示せた」腕に assert(false) を差し込んで動かし、本当に来ないかを確かめる
#   python3 alive.py newlangc(計測入り) ファイル…   !!! が、示せたのに来た腕
import subprocess,sys,os,re,tempfile
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
def arms(N,t):
    q=subprocess.run([N,'--check','/dev/stdin'],input=t.encode(),capture_output=True,env={**os.environ,'DEAD_ARMS':'1'}); D=defaultdict(set); C=defaultdict(set); K={}
    for l in q.stderr.decode(errors='replace').splitlines():
        m=re.match(r'BODY (\w+) (\d+) ARM (\w+) (\w+) \d+ \d+ \d+ (\w+) (\w+) (\w+)',l)
        if m:
            src,b,mode,k,why,wh,h=m.groups(); z=(src,int(b)); (D if mode=='def' else C)[z].add((why,wh)); K[z]=k
    return q.returncode,D,C,K,q.stderr.decode(errors='replace').splitlines()[-1:] 
def run(N,t,d,n):
    c=f'{d}/{n}.c'; x=f'{d}/{n}'; open(f'{d}/{n}.nl','wb').write(t.encode())
    q=subprocess.run([N,'--emit-c17-to',c,f'{d}/{n}.nl'],capture_output=True)
    if q.returncode: return 'EMIT '+q.stderr.decode(errors='replace')[-200:]
    q=subprocess.run(['gcc-14','-w','-std=c17','-O0',c,'-o',x],capture_output=True)
    if q.returncode: return 'CC'
    try: return subprocess.run([x],capture_output=True,timeout=10).returncode
    except subprocess.TimeoutExpired: return 'TIME'
def one(N,t,every=False):
    rc,D,C,K,e=arms(N,t)
    if rc: return 'refused',(e or [''])[0][-90:],[]
    dead=[b for b in D if K[b]!='logical' and all(w!='live' for w,_ in D[b]) and any(o=='outer' for _,o in D[b])]
    odd=[b[1] for b in dead if any(w=='live' for w,_ in C.get(b,()))]
    if not dead: return 'nodead','',[]
    B=t.encode()
    with tempfile.TemporaryDirectory() as d:
        r0=run(N,t,d,'a')
        if r0!=0: return 'base',str(r0),odd
        cuts=set()
        for src,b in dead:
            x=bytes.fromhex(src); p=B.find(x)
            while p>=0:
                if x[b:b+1]==b'{': cuts.add(p+b+1)
                p=B.find(x,p+1)
        s=B
        for p in sorted(cuts,reverse=True): s=s[:p]+b' assert(false);'+s[p:]
        r1=run(N,s.decode(),d,'b')
    return ('!!!' if isinstance(r1,int) and r1 else 'dead-ok' if r1==0 else 'x'),str(r1),odd
if __name__=='__main__':
    for f in sys.argv[2:]: 
        t=open(f).read(); print(f.split('/')[-1],*one(sys.argv[1],t))
