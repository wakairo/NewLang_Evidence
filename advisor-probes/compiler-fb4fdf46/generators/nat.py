import sys; sys.path.insert(0,'/tmp/w/t')
from funcs import F
import subprocess,re
ok=0
for n,s in F.items():
    open(f'entry/{n}.nl','w').write('export(c) '+s+'\n')
    r=subprocess.run(['/tmp/w/b_new/newlangc','--emit-c-library',f'entry/{n}',f'entry/{n}.nl'],capture_output=True,text=True)
    e=(r.stderr+r.stdout).strip().split('\n')[0][:230]; ok+=r.returncode==0
    m=re.search(r':1:(\d+)',e); p=' @ '+('export(c) '+s)[int(m.group(1))-1:][:60] if m else ''
    print(n,'OK' if r.returncode==0 else e+p)
print(ok,len(F))
