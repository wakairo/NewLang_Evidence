import sys,re,collections
from multiprocessing import Pool
sys.path.insert(0,'/home/user/w/d18/ev/cycle19_defc'); import norm
H=re.compile(r'^(?:static )?[^\n;=]*?\b(nl_fn_\d+)\([^\n]*\)?(?:\n    [^\n]*)*?\n\{\n(.*?)\n\}$',re.M|re.S)
def fns(t): return {m[1]:m[0] for m in H.finditer(t)}
def one(a):
    d,k,f=a
    A,B=[open(f'{d}/{k}.{x}.c').read() for x in 'ot']
    pre=lambda t:t[:t.find('nl_fn_')]
    a,b=fns(A),fns(B); K=collections.Counter(); ex=[]
    if pre(A)!=pre(B): K['prefix']+=1; 
    if set(a)!=set(b): K['set']+=1; ex.append(('set',f,sorted(set(a)^set(b))))
    for q in a:
        if q not in b: continue
        if norm.norm(a[q])==norm.norm(b[q]): K['same']+=1; continue
        u,v=[norm.norm(norm.forms(z)[0]) for z in(a[q],b[q])]
        K['form' if u==v else 'DIFF']+=1
        if u!=v: ex.append((q,f,k))
    return K,ex
if __name__=='__main__':
    d=sys.argv[1]; T=[]
    for l in open(d+'/res'):
        s=l.rstrip('\n').split('\t')
        if s[2]=='0' and s[3]=='0' and s[1].startswith('done'): T.append((d,s[4],s[5]))
    C=collections.Counter(); X=[]
    with Pool(4) as P:
        for K,ex in P.imap(one,T,16): C.update(K); X+=ex
    print(len(T),dict(C)); print(*X[:12],sep='\n')
