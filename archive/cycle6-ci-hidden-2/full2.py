# Registered tests on one fault: families whose .nl output changes first, then every other test that is not one of the 155 slow ones, then those.
import subprocess,os,re,time,hashlib,json,concurrent.futures as cf
from pathlib import Path
b='/tmp/h2/hb'; root='/tmp/h2/tree/'; env=dict(os.environ); base=dict(env); base.pop('CHF'); t=time.time(); W=os.environ.get('W','2')
L=json.loads(subprocess.check_output(['ctest','--test-dir',b,'--show-only=json-v1'],env=base))['tests']; num={x['name']:i for i,x in enumerate(L,1)}
def o(f,e): p=subprocess.run([b+'/newlangc',f],env=e,capture_output=True); return p.returncode,hashlib.md5(p.stdout+p.stderr).digest()
fs=[l.split('\t')[0] for l in open(root+'ci/minimum/corpus.tsv')]
os.chdir(root)
with cf.ThreadPoolExecutor(int(W)) as x: ch=[f for f,d in zip(fs,x.map(lambda f:o(f,env)!=o(f,base),fs)) if d]
print('changed',len(ch),ch[:4])
fam={m[1] for f in ch if (m:=re.search(r'tests/(p\d+)/',f))}; bn={os.path.basename(f) for f in ch}
BAD=('p694_named','p1544_native')
num={k:v for k,v in num.items() if not k.startswith(BAD)}; L=[n for n in L if n['name'] in num]
A=[n['name'] for n in L if n['name'].split('_')[0] in fam or any(q in a for a in n.get('command',[]) for q in bn)][:200]
H={l.split()[0] for l in open('/tmp/h2/heavy.txt')}; B=[n for n in num if n not in A and n not in H]; C=[n for n in num if n in H and n not in A]
STAGE=os.environ.get("STAGE"); 
for tag,S in ((("family",A),) if STAGE else (("family",A),("light",B),("heavy",C))):
    if not S: continue
    c=subprocess.run(['ctest','--test-dir',b,'-j',W,'--stop-on-failure','-I','0,0,0,'+','.join(str(num[n]) for n in S)],env=env,capture_output=True,text=True)
    h=[f'{x}:{k}' for x,k in re.findall(r'(\S+) \.+\s*\*\*\*(\w+)',c.stdout) if not re.match('p694_named|p1544_native',x)]
    print(tag,len(S),h,round(time.time()-t),flush=True)
    if h: print('RESULT',tag,h[:3]); break
else: print('RESULT NONE',len(ch),round(time.time()-t))
