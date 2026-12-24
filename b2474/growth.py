"""Exact worlds for k conditional insque after a (then k unconditional remque+free); equal worlds fused."""
import itertools
def key(m): return tuple(sorted((n,d['next'],d['prev']) for n,d in m.items() ) ,)
def ins(m,e,p):
    m={n:dict(d) for n,d in m.items()}; m[e]['next']=m[p]['next']; m[e]['prev']=p; m[p]['next']=e
    if m[e]['next']: m[m[e]['next']]['prev']=e
    return m
def rem(m,e):
    m={n:dict(d) for n,d in m.items()}; nx,pv=m[e]['next'],m[e]['prev']
    if nx: m[nx]['prev']=pv
    if pv: m[pv]['next']=nx
    del m[e]; return m
def fuse(ws): return list({key(w):w for w in ws}.values())
for k in range(1,7):
    names=[f'b{i}' for i in range(k)]; base={n:{'next':'','prev':''} for n in ['a','c']+names}; base=ins(base,'c','a')
    for label,choices in(('insert or not',lambda n,i:[None,'a']),('after a / after c',lambda n,i:['a','c'])):
        ws=[base]; tr=[1]
        for i,n in enumerate(names): ws=fuse([w if p is None else ins(w,n,p) for w in ws for p in choices(n,i)]); tr.append(len(ws))
        for n in names: ws=fuse([rem(w,n) for w in ws]); tr.append(len(ws))
        # interleaved: each inserted, used, removed before the next
        w2=[base]; pk=1
        for i,n in enumerate(names):
            w2=fuse([w if p is None else ins(w,n,p) for w in w2 for p in choices(n,i)]); pk=max(pk,len(w2)); w2=fuse([rem(w,n) for w in w2])
        print(k,label,'worlds after each step',tr,'| one at a time peak',pk)
