# definitions proved with contracts of the callees, and C from those proofs alone; against today's C
from defr2 import *
S='sumb/newlangc'; X=dict(NL_FOREIGN='1',NL_SPANALL='1',NL_SUM='21')
def ck(f,**e):
    try: p=subprocess.run([S,'--check',f],capture_output=True,timeout=200,env=dict(os.environ,**e))
    except subprocess.TimeoutExpired: return 9,'TIME'
    m=re.search(rb'error\(\w+\)\[([^\]]*)\]',p.stderr); return p.returncode,m[1].decode() if m else ''
def g(f):
    a=ck(f); b=ck(f,**X); c=ck(f,NL_BODY='none',**X) if not b[0] else b
    if a[0]: return f,a,b,c,None,None
    t=r(f,'first')
    try: p=subprocess.run([S,f],capture_output=True,timeout=200,env=dict(os.environ,NL_C_FROM='only',**X))
    except subprocess.TimeoutExpired: return f,a,b,c,'TIME',None
    if t[0] or p.returncode: return f,a,b,c,('RC',t[0],p.returncode),None
    A,D=fns(t[1])[1],fns(p.stdout)[1]; K=collections.Counter(); ex=[]
    lost=[l.split()[1:] for l in p.stderr.decode(errors='replace').split('\n') if l.startswith('LOST')]
    for q in A:
        if q not in D: K['missing']+=1; continue
        if norm.norm(A[q])==norm.norm(D[q]): K['same']+=1; continue
        u,v=[norm.norm(norm.forms(z)[0]) for z in(A[q],D[q])]; K['form' if u==v else 'DIFFERENT']+=1
        if u!=v: ex.append((q,u,v))
    return f,a,b,c,(K,lost),ex
if __name__=='__main__':
    with Pool(4) as P: R=P.map(g,fs,16)
    pickle.dump(R,open('sumc%s.pkl'%os.environ.get('SET',''),'wb')); C=collections.Counter
    print(len(R),'accepted now',sum(not x[1][0] for x in R)); print('verdict now/contracts/no body',C((x[1][0]==0,x[2][0]==0,x[3][0]==0) for x in R))
    print('lost by contracts',C(x[2][1] for x in R if not x[1][0] and x[2][0])); print('newly accepted',[x[0] for x in R if x[1][0] and not x[2][0]][:5])
    T=C(); L=C()
    for x in R:
        if x[4] and x[4][0] in('RC',) or x[4]=='TIME': T[x[4]]+=1
        elif x[4]: T.update(x[4][0]); L.update(l[1] for l in x[4][1])
    print('functions',T,'lost',L.most_common(12)); print([(x[0],e) for x in R if x[5] for e in x[5]][:2])
