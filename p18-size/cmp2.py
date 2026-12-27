import subprocess,sys,os,glob,collections
from concurrent.futures import ThreadPoolExecutor
exe,env,mode=sys.argv[1],sys.argv[2],sys.argv[3]
files=sorted(set(glob.glob('/tmp/p18/src/tests/**/*.nl',recursive=True)+glob.glob('/home/user/w/p2567/scale/*.nl')))
def run(f,x):
    e=dict(os.environ); 
    if not x:e['NEWLANG_ANSWERS']='off'
    o='/dev/stdout'
    a=[exe,'--check',f] if mode=='check' else [exe,'--emit-c-library','/tmp/p18/o/%d%s'%(hash(f)%10**9,x),f]
    try: r=subprocess.run(a,capture_output=True,env=e,timeout=60)
    except subprocess.TimeoutExpired: return ('T',b'')
    return r.returncode,r.stderr
def one(f): return f,run(f,''),run(f,env)
c=collections.Counter(); bad=[]
with ThreadPoolExecutor(4) as p:
    for f,a,b in p.map(one,files):
        c['same' if a==b else 'accept->reject' if a[0]==0 else 'REJECT->ACCEPT' if b[0]==0 else 'diag']+=1
        if a!=b: bad.append((f,a[0],b[0],b[1][:200].decode(errors='replace').split('error')[-1]))
print(len(files),dict(c)); c2=collections.Counter(x[3][:90] for x in bad)
for k,v in c2.most_common(12): print(v,k.replace('\n',' '))
open('/tmp/p18/bad.txt','w').write('\n'.join(map(str,bad)))
