import sys;sys.path.insert(0,'/tmp/w');import ratio
T={}
lab=dict((l.split()[0],l.split()[1]) for l in open('/tmp/w/log/more.txt')); lab.update({j:l.split()[1] for j,l in ratio.names.items() if 'ASan' in l})
for j,l in lab.items():
    for m in ratio.P.finditer(open(f'/tmp/w/log/{j}.txt').read()): T.setdefault(m[1],{})[l]=float(m[3])
import statistics as s
# runner speed: median over tests of time / (test median)
med={n:s.median(d.values()) for n,d in T.items() if len(d)>=5}
sp={l:s.median(d[l]/med[n] for n,d in T.items() if l in d and med.get(n,0)>5) if any(l in d and med.get(n,0)>5 for n,d in T.items()) else 0 for l in lab.values()}
print({k:round(v,2) for k,v in sp.items()})
rows=[]
for n,d in T.items():
    lim=ratio.inv.get(n,{}).get('TIMEOUT',1500); v=sorted(((x,l) for l,x in d.items() if l!='main-ASanB'),reverse=True) or [(d['main-ASanB'],'main-ASanB')]
    rows.append((v[0][0]/lim,n,lim,v[0][1],v[0][0],s.median(x for x,_ in v),len(v)))
rows.sort(reverse=True)
for r in rows[:28]: print('%.2f %s limit=%g %s=%.0f median=%.0f n=%d'%r)
print('--- normal speed runs (<=1.1)')
R=[]
for n,d in T.items():
    v=[(x,l) for l,x in d.items() if 0<sp[l]<=1.1]
    if v:
        x,l=max(v); lim=ratio.inv.get(n,{}).get('TIMEOUT',1500); R.append((x/lim,n,lim,x,l))
for r in sorted(R,reverse=True)[:14]: print('%.3f %s limit=%g %.0f %s'%r)
