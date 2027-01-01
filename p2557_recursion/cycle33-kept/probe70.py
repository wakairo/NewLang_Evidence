# For programs that main accepts and the new check refuses: does the new check still know every place that truly keeps its contents?
import re,subprocess,sys
sys.argv=['x','/tmp/b/r62/newlangc','0','0']
src=open('/tmp/p/rnd70.py').read(); src=src[:src.index('def one(s)')]
src=src.replace("    bad=any(","    return t,names,init,B,tail,k\n    bad=any(",1); exec(src)
def truth(names,init,B):
    K=set(names)
    for inp in((1,2,3,True),(1,2,3,False)):
        E=dict(zip('pqr',inp[:3])); E.update({a:E[b] for a,b in zip(names,init)}); S=dict(E); f=inp[3]
        def ex(B,i):
            for x in B:
                if x[0]=='set': E[x[1]]=E[x[2]]
                elif x[0]=='if':
                    c=x[1]; v=f if c=='f' else (i==int(c[8:-1]) if c.startswith('i ==') else E[c.split(' <= ')[0]]<=E[c.split(' <= ')[1]])
                    ex(x[2] if v else x[3],i)
                elif x[0]=='loop':
                    for j in range(x[1]): ex(x[2],j)
        for i in range(9):
            K={a for a in K if E[a]==S[a]}; ex(B,i)
    return K

import itertools
U=itertools.count()
def inductive(names,init,B):
    """the largest set of places that every iteration leaves alone or gives back what they hold at that moment"""
    # state: place -> (symbol, contents id)
    def ex(B,st):
        for x in B:
            if x[0]=='set':
                y=st[x[2]][0] if x[2] in st else x[2]
                if st[x[1]][0]!=y: st[x[1]]=(y,next(U))
            elif x[0]=='if':
                a=ex(x[2],dict(st)); b=ex(x[3],dict(st)); st={n:st[n] if a[n][1]==b[n][1]==st[n][1] else (next(U),next(U)) for n in st}
            elif x[0]=='loop': st=loop(x[2],st)
        return st
    def loop(B,st):
        K=set(st)
        while 1:
            h={n:st[n] if n in K else (next(U),next(U)) for n in st}; e=ex(B,dict(h)); D={n for n in K if e[n][1]!=h[n][1]}
            if not D: return h
            K-=D
    st={n:(v,next(U)) for n,v in zip(names,init)}; h=loop(B,st); return {n for n in names if h[n]==st[n]}
L=[int(a) for a in open('/tmp/p/lost.txt').read().split()]
tot=miss=0
for s in L:
    t,names,init,B,tail,k=gen(s); K=inductive(names,init,B); assert K<=truth(names,init,B)
    t=re.sub(r'let w(\d+) = (\w+) - (\w+);',r'let w\1 = \2;',t)
    for a in sorted(K):
        v=init[names.index(a)]
        p=t.replace('else { unit }; ','else { unit }; if (%s == %s) { unit } else { let zz = u8(0) - %s; }; '%(a,v,a),1) if t.count('\nloop (i = u8(0)) { if (i >= u8(9)) { break unit; } else { unit }; ') else None
        open('/tmp/sp/pr.nl','w').write(p); tot+=1
        r=subprocess.run([N,'--check','/tmp/sp/pr.nl'],capture_output=True,text=True)
        if r.returncode: miss+=1; print(s,a,v,r.stderr.split('\n')[0][-110:])
print(len(L),'programs',tot,'true places',miss,'not known')
