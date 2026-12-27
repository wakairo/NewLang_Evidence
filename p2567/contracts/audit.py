import json,os,re,collections,subprocess,glob
from multiprocessing import Pool
def one(z):
    n,i,s=z;p=f'/dev/shm/au{os.getpid()}.nl';open(p,'w').write(s)
    a=subprocess.run(['/tmp/m/sS','--check',p],capture_output=True,text=True,env=dict(os.environ,NL_SUM='11',NL_AUDIT='1'))
    return n,i,a.returncode,sorted(set(re.findall(r'AUDIT (\w+ \w+)',a.stderr)))
if __name__=='__main__':
    Z=[]
    for f in glob.glob('/tmp/m/sets/*.jsonl'):
        for i,l in enumerate(open(f)):
            d=json.loads(l)
            if 'source' in d:Z.append((os.path.basename(f)[:-6],i,d['source']))
    for f in subprocess.run(['find','/tmp/m/sum/tests','/tmp/m/ord','/tmp/m/t18/archive','/tmp/m/t17/archive','-name','*.nl'],capture_output=True,text=True).stdout.split(): Z.append((f,0,open(f,errors='replace').read()))
    with Pool(4) as p:Q=p.map(one,Z,16)
    c=collections.Counter()
    ex={}
    for n,i,rc,a in Q:
        for k in {x.split()[0] for x in a}: c[k,rc==0]+=1; ex.setdefault(k,[]).append((n,i,[x for x in a if x.startswith(k)]))
    print(len(Q),c)
    for k in ex:print(k,ex[k][:12])
    json.dump(ex,open('/tmp/m/audit.json','w'))
