import subprocess,re,glob,sys
from concurrent.futures import ThreadPoolExecutor as T
F=sorted(glob.glob('/tmp/w/in/*.nl'))+[f for f in glob.glob('/home/user/NewLang_Compiler/tests/**/*',recursive=True) if f.endswith(('.nl','.pank'))]
def r(b,f):
    try:
        p=subprocess.run([b,'--check',f],capture_output=True,text=True,errors='replace',timeout=6);m=re.findall(r'\[([A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+)\]',p.stderr);return p.returncode,m[0] if m else ''
    except subprocess.TimeoutExpired:return 'TO',''
def g(f): return f,r('/tmp/w/bold/newlangc',f),r('/tmp/w/bnew/newlangc',f)
R=list(T(4).map(g,F));print(len(F),'lost',sum(a[0]==0!=b[0] for _,a,b in R),'gain',sum(b[0]==0!=a[0] for _,a,b in R),'TO',sum(b[0]=='TO' for _,a,b in R),'internal',sum('INTERNAL' in a[1] for _,a,b in R),sum('INTERNAL' in b[1] for _,a,b in R))
for f,a,b in R:
    if a!=b or 'INTERNAL' in b[1]:print(f[-70:],a,b)
