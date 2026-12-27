import json,subprocess,difflib,sys,collections,os,re,glob
sys.path.insert(0,'/tmp/p18')
from norm import norm
c=collections.Counter()
for l in sum([open(x).read().splitlines() for x in glob.glob('/tmp/p18/qc?.txt')],[]):
    f,i,v,e=json.loads(l)
    s=json.loads(open(f).read().split('\n')[i])['source']
    a,b=[subprocess.run(['/tmp/p18/nl_e2','/dev/stdin'],input=s,capture_output=True,text=True,env={**os.environ,'NEWLANG_ANSWERS':x}).stdout for x in('off','on')]
    D=[t for t in difflib.unified_diff(norm(a).split('\n'),norm(b).split('\n'),lineterm='',n=0) if t[:3] not in('+++','---','@@ ') and t[0] in '+-']
    k=' | '.join(re.sub(r'\d+','N',t) for t in D[:4]); c[k]+=1
    if c[k]==1: print(f[-30:],i); print('\n'.join(D[:7]))
print(c.values())
