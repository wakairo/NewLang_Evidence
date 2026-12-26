import sys,re,subprocess,time
sys.path.insert(0,'/tmp/n'); from gen import F
from concurrent.futures import ThreadPoolExecutor
def chk(b,t,n):
    p=f'/tmp/n/{b}_{n}.nl'; open(p,'w').write(t); t0=time.time()
    r=subprocess.run([f'/tmp/w/b_{b}/newlangc','--check',p],capture_output=True,text=True,timeout=60)
    m=re.search(r':(\d+):(\d+)-\S+ .*?\[([A-Z0-9-]+)\]:? ?(.*)',r.stderr+r.stdout); return ('OK' if r.returncode==0 else f'{m[3]}@{m[2]} {m[4][:60]}' if m else (r.stderr+r.stdout)[:150]),round(time.time()-t0,2)
def one(n): return n,[chk('old',F[n]+'\nfn main() -> unit { unit }\n',n+'_def'),chk('new',F[n]+'\n',n+'_def')],chk('new',F[n]+'\nfn main() -> unit { unit }\n',n+'_m')
with ThreadPoolExecutor(3) as e: R=list(e.map(one,F))
for n,d,m in R: print(n,d,'' if m[0]==d[1][0] else ('WITHMAIN',m))
print(sum(d[0][0]=='OK' for _,d,_ in R),sum(d[1][0]=='OK' for _,d,_ in R),sum(m[0]=='OK' for *_,m in R),len(R))
