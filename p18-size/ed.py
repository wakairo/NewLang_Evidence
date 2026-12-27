import sys,subprocess,difflib,collections
sys.path.insert(0,'/tmp/p18')
from norm import norm
c=collections.Counter(); seen={}
for l in open('/tmp/p18/dl.txt'):
    f,m=l.split()
    if m!='c17': continue
    a,b=[subprocess.run([x,f],capture_output=True,text=True) for x in('/tmp/p18/nloff','/tmp/p18/nl_e2')]
    if b.returncode: k='REJECT '+b.stderr[:150].split('error')[-1]
    else:
        x,y=norm(a.stdout).split('\n'),norm(b.stdout).split('\n')
        D=[t for t in difflib.unified_diff(x,y,lineterm='',n=0) if t[:3] not in('+++','---') and t[0] in'+-']
        k='numbers' if not D else 'text '+D[0][:60]; seen.setdefault(k,D[:8])
    c[k]+=1; seen.setdefault(k,f)
    if not k.startswith('num'): print(f[20:],k[:120])
for k,v in c.most_common(): print(v,k[:150],seen[k])
