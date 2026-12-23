"""Random single-line faults in src. mut.py WORKER SEED SECONDS"""
import sys,re,random,subprocess,json,hashlib,time,shutil
from pathlib import Path
w,seed,limit=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]); R=random.Random(seed); t0=time.time()
root=Path(f'/tmp/hf/w{w}'); src=root/'t/src'; b=root/'b'
if not b.exists():
    (root/'t').mkdir(parents=True)
    for d in Path('/tmp/int').iterdir():
        if d.name in('.git','src'): continue
        (root/'t'/d.name).symlink_to(d)
    shutil.copytree('/tmp/int/src',src)
    subprocess.run(['cmake','-S',root/'t','-B',b,'-DCMAKE_C_COMPILER=/usr/bin/gcc-14','-DCMAKE_BUILD_TYPE=Debug','-DNEWLANG_FRONTEND_ONLY=ON','-DBUILD_TESTING=OFF','-DCMAKE_C_FLAGS=-w'],check=True,capture_output=True)
def build(): return subprocess.run(['make','-C',b,'newlangc'],capture_output=True).returncode==0
assert build(); base=root/'base'; shutil.copy(b/'newlangc',base)
files=open('/tmp/nl.txt').read().split(); S=random.Random(1).sample(files,500)
def obs(c):
    o={}
    for f in S:
        try: p=subprocess.run([c,f],capture_output=True,timeout=10); d=re.findall(rb'\[([A-Z0-9-]+)\]',p.stderr); o[f]=(p.returncode,hashlib.md5(p.stdout).hexdigest(),str(d[:1]))
        except subprocess.TimeoutExpired: o[f]=('T','','')
    return o
B=obs(base)
sites=[(p,i) for p in sorted(src.iterdir()) for i,l in enumerate(p.read_text().split('\n')) if not l.lstrip().startswith(('//','*','/*','#')) and re.search(r'\bif \(.*\) (\{|return|goto)|[^-]<=? |>=? |&& |\|\| | == | != |\+ 1\b| = true;| = false;',l)]
ops=[(r'\bif \((.*)\) (\{|return|goto)',r'if (0 && (\1)) \2'),(r' < ',' <= '),(r' <= ',' < '),(r' > ',' >= '),(r' >= ',' > '),(r' && ',' || '),(r' \|\| ',' && '),(r' == ',' != '),(r' != ',' == '),(r'\+ 1\b','+ 2'),(r'= true;','= false;'),(r'= false;','= true;')]
out=open(root/f'log-{seed}.jsonl','w')
while time.time()-t0<limit:
    p,i=R.choice(sites); L=p.read_text(); ls=L.split('\n'); c=[(a,z) for a,z in ops if re.search(a,ls[i])]
    if not c: continue
    a,z=R.choice(c); new=re.sub(a,z,ls[i],count=1); old=ls[i]; ls[i]=new; p.write_text('\n'.join(ls))
    r={'file':p.name,'line':i+1,'old':old,'new':new}
    if build():
        N=obs(b/'newlangc'); d=[(B[f],N[f],f) for f in S if N[f]!=B[f]]; r['n']=len(d)
        k={'false_accept':0,'false_reject':0,'other_code':0,'crash':0,'diagnostic':0}
        for x,y,f in d:
            k['crash' if y[0]=='T' or y[0] not in(0,2,3) else 'false_accept' if x[0]!=0==y[0] else 'false_reject' if x[0]==0!=y[0] else 'other_code' if x[0]==0 else 'diagnostic']+=1
        r['kind']=k; r['ex']=[f for *_,f in d[:3]]
    else: r['n']=-1
    p.write_text(L); out.write(json.dumps(r)+'\n'); out.flush()
build(); print(w,'done',round(time.time()-t0))
