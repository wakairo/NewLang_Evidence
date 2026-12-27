"""Refusals that only a call finds: the definition passed, the note names the call."""
import subprocess,sys,json,os,re,collections
from multiprocessing import Pool
def one(z):
    n,i,s=z;p=f'/dev/shm/cr{os.getpid()}.nl';open(p,'w').write(s)
    a=subprocess.run(['/tmp/m/sA','--check',p],capture_output=True,text=True).stderr
    m=re.search(r'error\((\w+)\)\[([^\]]*)\]: (.*)',a)
    return n,i,m and m.group(2),'while checking this call' in a, m and m.group(3)
if __name__=='__main__':
    R=[json.loads(x) for x in open(sys.argv[1])]
    src={}
    Z=[]
    for r in R:
        if r['FF'][0]!=0:
            if r['set'] not in src: src[r['set']]=[json.loads(x).get('source') for x in open('/tmp/m/sets/'+r['set']+'.jsonl')]
            Z.append((r['set'],r['i'],src[r['set']][r['i']]))
    with Pool(2) as p: Q=p.map(one,Z,16)
    json.dump(Q,open('callref.json','w'))
    c=collections.Counter((q[2],q[4]) for q in Q if q[3]);t=collections.Counter(q[2] for q in Q)
    print(len(Q),sum(q[3] for q in Q))
    for (k,m),v in c.most_common(50):print(v,t[k],k,m,next((q[0],q[1]) for q in Q if q[3] and (q[2],q[4])==(k,m)))
