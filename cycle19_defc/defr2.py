import pickle,re,collections,difflib,sys,os
from defc import *
import norm
def fns(c):
    o={}; head=[]; cur=None
    for l in c.decode().split('\n'):
        m=re.match(r'static .*?\bnl_fn_(\d+)\(.*\)$',l)
        if m: cur=m[1]; o[cur]=[]
        if cur is None:
            if not re.match(r'static .*\bnl_fn_\d+\(.*\);$',l): head.append(l)
        else: o[cur].append(l)
        if l=='}': cur=None
    return '\n'.join(head),{k:'\n'.join(v) for k,v in o.items()}
def cmp(x):
    out=[]
    for k in(1,2):
        (h,a),(i,b)=fns(x[2][0][1]),fns(x[2][k][1])
        for q in a:
            if a[q]==b.get(q): out.append((k,'identical',x[0],q,'')); continue
            p,r=norm.norm(a[q]),norm.norm(b.get(q,''))
            if '?nl' in p: out.append((k,'UNBOUND',x[0],q,p[p.index('?nl'):][:60])); continue
            if p==r: out.append((k,'names',x[0],q,'')); continue
            (u,m),(v,n)=norm.forms(a[q]),norm.forms(b.get(q,'')); u,v=norm.norm(u),norm.norm(v)
            out.append((k,'form' if u==v else 'DIFFERENT',x[0],q,(m,n) if u==v else '\n'.join(list(difflib.unified_diff(u.split('\n'),v.split('\n'),lineterm='',n=0))[2:12])))
        if h!=i: out.append((k,'HEAD',x[0],'',''))
        if set(a)!=set(b): out.append((k,'SET',x[0],'',''))
    return out
if __name__=='__main__':
    R=[x for x in pickle.load(open('defc%s.pkl'%os.environ.get('SET',''),'rb')) if x[2]]
    with Pool(4) as P: Q=[y for z in P.imap(cmp,R,32) for y in z]
    for k in(1,2): print(['','last','def'][k],collections.Counter(y[1] for y in Q if y[0]==k))
    n=0
    for y in Q:
        if y[1].isupper() and n<8: n+=1; print(y[0],y[1],y[2],y[3]); print(y[4])
    pickle.dump(Q,open('cmp%s.pkl'%os.environ.get('SET',''),'wb'))
