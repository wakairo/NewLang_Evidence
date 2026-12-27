"""usage: pubc.py PART PARTS OUT : off vs answers on public sets: verdict, stderr, C (numbers renamed)"""
import json,glob,os,subprocess,sys,difflib,collections,time,resource
sys.path.insert(0,'/tmp/p18')
from norm import norm
P,N,O=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
c=collections.Counter(); o=open(O,'w'); k=0; T=[0,0]
for f in sorted(glob.glob('/home/user/w/p2567/pub/*.jsonl')):
    for i,l in enumerate(open(f)):
        d=json.loads(l)
        if 'source' not in d: continue
        k+=1
        if k%N!=P: continue
        r=[]
        for j,x in enumerate(('off','on')):
            t=resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime
            r.append(subprocess.run(['/tmp/p18/nl_e2','/dev/stdin'],input=d['source'],capture_output=True,text=True,env={**os.environ,'NEWLANG_ANSWERS':x})); T[j]+=resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime-t
        a,b=r
        if (a.returncode,a.stderr)!=(b.returncode,b.stderr): v='VERDICT %d->%d'%(a.returncode,b.returncode)
        elif a.stdout==b.stdout: v='same'
        else:
            D=[t for t in difflib.unified_diff(norm(a.stdout).split('\n'),norm(b.stdout).split('\n'),lineterm='',n=0) if t[:3] not in('+++','---') and t[0]in'+-']
            v='text' if D else 'numbers'
        c[a.returncode==0,v]+=1
        if v not in('same','numbers'): o.write(json.dumps([f,i,v,b.stderr[:300]])+'\n'); o.flush()
print(P,dict(c),[round(x,1) for x in T])
