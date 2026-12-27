import re,sys,subprocess,difflib,collections
sys.path.insert(0,'/tmp/p18')
from norm import norm as f
kinds=collections.Counter(); ex={}
for l in open('/tmp/p18/l1.txt'):
    w=l.split()
    if len(w)!=3 or not w[2].startswith('/'): continue
    a,b=[f(subprocess.run([x,w[2]],capture_output=True,text=True).stdout).split('\n') for x in('/tmp/p18/lb/newlangc','/tmp/p18/lastc')]
    D=[x for x in difflib.unified_diff(a,b,lineterm='',n=0) if x[0] in '+-' and x[:3] not in('+++','---')]
    k=(D[0][:1]+re.sub(r'#?\d+','N',D[0][1:].strip()))[:90]
    kinds[k]+=1; ex.setdefault(k,(w[2],D[:6],len(a),len(b)))
for k,v in kinds.most_common(12): print(v,k); print('   ',ex[k])
