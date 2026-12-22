import subprocess,glob,os,collections,re
from concurrent.futures import ThreadPoolExecutor
fs=[f for f in sorted(glob.glob('/tmp/p2432/tests/**/*.nl',recursive=True)) if re.search(r'struct\s+(\w+)\s*\{[^}]*Option<ptr<\1>>',open(f,errors='ignore').read())]
def go(b,f,**k): q=subprocess.run([b,f],capture_output=True,env=dict(os.environ,**k),timeout=50); return q.returncode,q.stdout,q.stderr.decode(errors='ignore')
def code(e): m=re.search(r'\[([A-Z0-9-]+)\]',e); return m[1] if m else ''
def one(i):
    f=fs[i]; a=go('/tmp/b0/newlangc',f); b=go('/tmp/b2/newlangc',f,NL_PROTO_REPR='u',NL_PROTO_MANY='1',NL_PROTO_ALL='1'); r=None
    via=b'link layout' in b[1]
    if b[0]==0 and via:
        c=f'/tmp/q/cg/o{i}.c'; open(c,'wb').write(b[1]); q=subprocess.run(['gcc','-std=c17','-pedantic','-Wall','-Wextra','-Werror','-O2','-fsanitize=address,undefined','-fno-sanitize-recover=all',c,'-o',c[:-2]],capture_output=True,text=True)
        r='CC '+q.stderr[:200] if q.returncode else subprocess.run([c[:-2]],capture_output=True).returncode
    return f,a[0],code(a[2]),b[0],code(b[2]),via,r
with ThreadPoolExecutor(4) as ex: R=list(ex.map(one,range(len(fs))))
C=collections.Counter((x[1],x[2] if x[1]!=3 else '*',x[3],x[4] if x[3]!=3 or x[1]!=3 else '*',x[5],x[6]) for x in R)
print(len(fs)); [print(v,k) for k,v in C.most_common()]
print('accept change 3->0/4:',[ (x[0].split('tests/')[1],x[2],x[3]) for x in R if x[1]==3 and x[3]!=3][:20])
import json; json.dump(R,open('/tmp/q/one.json','w'))
