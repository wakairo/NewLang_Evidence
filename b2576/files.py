import subprocess,sys,hashlib,os,re
from concurrent.futures import ThreadPoolExecutor
A,B=sys.argv[1:3]
seen={}
for r in ('/home/user/NewLang_Compiler','/home/user/NewLang_Evidence'):
    for d,ds,fs in os.walk(r):
        if '.git' in ds: ds.remove('.git')
        for f in fs:
            if f.endswith('.nl'):
                p=os.path.join(d,f)
                try: h=hashlib.sha1(open(p,'rb').read()).digest()
                except OSError: continue
                seen.setdefault(h,p)
L=sorted(seen.values())
def run(c,p):
    try: r=subprocess.run([c,os.path.basename(p)],cwd=os.path.dirname(p),capture_output=True,timeout=60)
    except subprocess.TimeoutExpired: return ('T',)
    return r.returncode,r.stdout,r.stderr
def one(p): 
    a,b=run(A,p),run(B,p); return p,a,b
n=d=ok=0
with ThreadPoolExecutor(4) as ex:
    for p,a,b in ex.map(one,L):
        n+=1; ok+=a[0]==0
        if a!=b:
            d+=1; print(p,a[0],b[0],a[-1][:200] if a[0] else '',b[-1][:200] if b[0] else '',flush=True)
print('files',n,'accepted before',ok,'different',d)
