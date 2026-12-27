import sys; EXE,SEED=sys.argv[1],int(sys.argv[2]); sys.argv=['x']
import fuzz; from fuzz import *
# find the failing single call
k,s,src=fuzz.one((EXE,SEED,True)); 
g=Gen(SEED)
import re
main=src.split('fn main() -> unit {')[1].split(' unit }\n')[0]
calls=re.findall(r" f\(.*?\);\n",main) if g.kind=='array' else [m for m in re.findall(r" let c\d+ = .*?\n loan_write.*?;\n",main,re.S)]
def ok(m):
    open('sh.nl','w').write(g.source(m)); q=subprocess.run([EXE,'--check','sh.nl'],capture_output=True,text=True); return q.returncode,q.stderr
CALL=[c for c in calls if ok(c)[0]][0]
def pred():
    try: a=ok('')[0]==0
    except Exception: return False
    return a and 'DIVISION' in ok(CALL)[1]
def shrink(b):
    ch=False;i=0
    while i<len(b):
        s=b.pop(i)
        if pred(): ch=True; continue
        b.insert(i,s)
        if s[0]=='if':
            for k in (2,3):
                if s[k]:
                    b[i:i+1]=s[k]
                    if pred(): ch=True; break
                    b[i:i+len(s[k])]=[s]
        for x in b[i]:
            if isinstance(x,list) and x and isinstance(x[0],tuple): ch|=shrink(x)
        i+=1
    return ch
while shrink(g.body) or any(shrink(h[1]) for h in g.helpers): pass
print(g.source(CALL)); print(ok(CALL)[1])
