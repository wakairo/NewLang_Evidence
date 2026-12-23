import sys,subprocess,random
seeds=sys.argv[2:]; BIN=sys.argv[1]; sys.argv=['x',BIN,'0','0','af2']
import allocfuzz as A
def code(b):
    open('ash.nl','w').write(A.full(b,0)); k=subprocess.run([BIN,'ash.nl'],capture_output=True,text=True); c=subprocess.run([BIN,'--check','ash.nl'],capture_output=True).returncode; return ('C17 ' if c==0 and k.returncode else '')+k.stderr.split('[')[-1].split(']')[0]
def cands(b):
    for i,s in enumerate(b):
        yield b[:i]+b[i+1:]
        for j,x in enumerate(s):
            if isinstance(x,list) and s[0]!='exit':
                yield b[:i]+x+b[i+1:]
                if s[0]!='grant' or j!=2:
                    for c in cands(x): yield b[:i]+[s[:j]+(c,)+s[j+1:]]+b[i+1:]
        if s[0]=='exit':
            for c in cands(s[3]): yield b[:i]+[s[:3]+(c,)]+b[i+1:]
def valid(b):
    try:
        for f in [lambda q:False]+[(lambda q,k=k:q==k) for k in range(1,14)]+[(lambda q,k=k:q>=k) for k in range(1,14)]: A.sim(b,f)
        return True
    except (A.Bad,Exception): return False
for s in seeds:
    b=A.gen(int(s)); w=code(b); go=True
    while go:
        go=False
        for c in cands(b):
            if valid(c) and code(c)==w: b=c; go=True; break
    print(s,w); code(b); print(A.text(b,0).split('\n')[2]); print(subprocess.run([BIN,'ash.nl'],capture_output=True,text=True).stderr[:200])
