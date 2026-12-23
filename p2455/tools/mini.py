import sys,subprocess; sys.path.insert(0,'/home/user/NewLang_Compiler/tests/p2455'); sys.dont_write_bytecode=True
import forms as m
# delete steps while the first diagnostic stays; responsibilities are kept by simulate
import programs,time; T0=time.time()
BIN=sys.argv[1]; k=int(sys.argv[2]); SD=(0,); NEED=sys.argv[3]
def bad(st):
    try: 
        m.simulate(st)
        for _,_,f in programs.failures(3): m.simulate(st,f)
    except Exception: return False
    if time.time()-T0>25: return False
    for sd in SD:
        open('/tmp/w/mini%d.nl'%k,'w').write(m.Source(st,seed=k+sd*1000).text)
        r=subprocess.run([BIN,'/tmp/w/mini%d.nl'%k],capture_output=True,text=True)
        if NEED in r.stderr: return True
    return False
def variants(st):
    for i,s in enumerate(st):
        yield st[:i]+st[i+1:]
        kind,*r=s
        subs=[j for j,x in enumerate(r) if isinstance(x,list) and (not x or isinstance(x[0],tuple) and x[0][0] in('domain','grant','read','write','free','if','match','loop','exit','until'))]
        if kind=='grant': subs=[3,4]
        elif kind=='until': subs=[1,2,3]
        elif kind=='exit': subs=[]
        for j in subs:
            if kind in('if','match'): yield st[:i]+r[j]+st[i+1:]
            for v in variants(r[j]): yield st[:i]+[(kind,*r[:j],v,*r[j+1:])]+st[i+1:]
st=m.Generator(k).steps; assert bad(st)
go=True
while go:
    go=False
    for v in variants(st):
        if len(str(v))<len(str(st)) and bad(v): st=v; go=True; break
T0=time.time(); bad(st); print(st); (lambda *a:0)(open('/tmp/w/mini%d.nl'%k).read())
