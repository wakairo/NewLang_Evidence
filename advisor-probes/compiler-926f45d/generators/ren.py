# accepted programs: rename main to entry0 (definition-only unit) and add an unrelated function
import glob,re,subprocess,collections,os
from concurrent.futures import ThreadPoolExecutor
N='/tmp/w/b_new/newlangc'
def ck(t,p):
    open(p,'w').write(t); r=subprocess.run([N,'--check',p],capture_output=True,text=True,timeout=40); os.remove(p)
    m=re.search(r'\[([A-Z0-9-]+)\]',r.stderr+r.stdout); return 'OK' if r.returncode==0 else m[1] if m else '?'
def one(a):
    i,f=a; t=open(f).read()
    if ck(t,f'/tmp/w/t/r{i}.nl')!='OK' or 'fn main()' not in t: return None
    return f,ck(re.sub(r'\bmain\b','entry0',t),f'/tmp/w/t/r{i}.nl'),ck(t+'\nfn unrelated0(a: u8) -> u8 { a }\n',f'/tmp/w/t/r{i}.nl')
with ThreadPoolExecutor(2) as e: R=[x for x in e.map(one,enumerate(sorted(glob.glob('/tmp/probes/**/*.nl',recursive=True)))) if x]
print(len(R),'renamed',collections.Counter(x[1] for x in R).most_common(8)); print('unrelated',collections.Counter(x[2] for x in R).most_common(5))
print([x[0].split('probes/')[-1] for x in R if x[1]!='OK'][:12])
