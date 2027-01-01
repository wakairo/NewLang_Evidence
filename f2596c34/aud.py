# 使える要約の行が、版の間で同じか。使えない要約は全部「不明」か。
import glob,subprocess,json,collections,sys
from concurrent.futures import ThreadPoolExecutor
A,B=sys.argv[1:3]; fs=sorted(glob.glob('/tmp/trk/*.nl')+glob.glob('/tmp/pool/*.nl'))[int(sys.argv[4])::int(sys.argv[3])]
def go(c,f):
    r=subprocess.run([c,'--audit-summaries',f],capture_output=True,text=True); return r.returncode,r.stderr,[json.loads(l) for l in r.stdout.splitlines()]
n=collections.Counter(); ex={}
def note(k,f,x=None): n[k]+=1; ex.setdefault(k,(f,x))
def one(f):
    o=[]; a=go(A,f); b=go(B,f)
    if (a[0],a[1])!=(b[0],b[1]): o.append(('verdict',(a[0],b[0])))
    if len(a[2])!=len(b[2]): o.append(('lines',None)); return f,o
    for x,y in zip(a[2],b[2]):
        if 'collected' not in x:
            o.append(('other same',None) if x==y else ('other differs '+','.join(k for k in x if x[k]!=y.get(k)),(x,y))); continue
        k=y.pop('relations_known')
        if x['collected'] and x['unused'] is None:
            o.append(('usable same',None) if x==y and k else ('USABLE DIFFERS',(x,y)))
            if x['effects_known'] is False: o.append(('usable, was unknown',x))
        else: o.append(('unusable all unknown',None) if not k and not y['effects_known'] and y['returns'] is None and y['holds']=='unknown' and not(y['premises'] or y['effects'] or y['relations']) else ('UNUSABLE TELLS',y))
    return f,o
with ThreadPoolExecutor(6) as p:
    for f,o in p.map(one,fs):
        for k,x in o: note(k,f,x)
for k,v in n.items(): print(v,k,str(ex[k])[:600] if 'same' not in k and 'all unknown' not in k else '')
