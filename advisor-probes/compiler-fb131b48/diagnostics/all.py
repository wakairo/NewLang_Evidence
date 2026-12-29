import subprocess,re
src=open('/tmp/dg/mk.py').read(); ns={}
exec(src[:src.index('for n,a,b in M')],ns); s=ns['s']; M=ns['M'][:16]
fixed=lambda n:None
done=set(); cur=set(n for n,_,_ in M if n not in('mask','return_tail'))
def build(c):
    t=s
    for n,a,b in M:
        if n in c and a in t: t=t.replace(a,b,1)
        elif n in c: c.discard(n)
    return t
for v in('old','new'):
    c=set(cur); r=0
    while c and r<30:
        t=build(c); open('/tmp/dg/all.nl','w').write(t)
        p=subprocess.run([f'/tmp/b_{v}/newlangc','--errors=some','--emit-c-library','/tmp/dg/o','/tmp/dg/all.nl'],capture_output=True,text=True)
        L=[int(x) for x in re.findall(r':(\d+):\d+-[\d:]+: error',p.stderr)]
        r+=1; hit=set()
        # a planted mistake is repaired when a message points at its line
        T=t.split('\n')
        for n,a,b in M:
            if n in c:
                key=b.strip().split('\n')[0]
                if any(key in T[l-1] or key in T[l-2] for l in L): hit.add(n)
        print(v,'round',r,'errors',len(L),'left',len(c),'pointed at',sorted(hit))
        if not hit: print(p.stderr[:800]); break
        c-=hit
