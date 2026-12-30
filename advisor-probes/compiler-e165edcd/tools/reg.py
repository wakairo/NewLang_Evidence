import subprocess,re,glob
from concurrent.futures import ThreadPoolExecutor as T
F=glob.glob('/tmp/w/probes/**/*.nl',recursive=True)+[f for f in glob.glob('/tmp/w/4b8cfdd8/tests/**/*',recursive=True)+glob.glob('/tmp/w/4b8cfdd8/examples/**/*',recursive=True) if f.endswith(('.nl','.pank'))]
def r(b,f):
    try:
        p=subprocess.run([b,'--check',f],capture_output=True,text=True,errors='replace',timeout=6);m=re.findall(r'\[([A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+)\]',p.stderr);return p.returncode,m[0] if m else ''
    except subprocess.TimeoutExpired:return 'TO',''
R=list(T(3).map(lambda f:(f,r('/tmp/w/bold/newlangc',f),r('/tmp/w/bnew/newlangc',f)),F))
print(len(F),'lost',sum(a[0]==0!=b[0] for _,a,b in R),'gain',sum(b[0]==0!=a[0] for _,a,b in R),'TO',sum(b[0]=='TO' for _,a,b in R),'internal',sum('INTERNAL' in a[1] for _,a,b in R),sum('INTERNAL' in b[1] for _,a,b in R))
for f,a,b in R:
    if a!=b or 'INTERNAL' in b[1]:print(f[-80:],a,b)
