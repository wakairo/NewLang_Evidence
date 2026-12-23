import subprocess,sys,concurrent.futures as c
A,B=sys.argv[1:3]; F=open('/tmp/nl.txt').read().split()
def r(f):
    o=[]
    for b in (A,B):
        p=subprocess.run([b,'--check',f],capture_output=True); o.append((p.returncode,p.stderr[-400:]))
    return f,o
with c.ThreadPoolExecutor(4) as e: R=list(e.map(r,F))
import collections
C=collections.Counter((a[0],b[0]) for _,(a,b) in R); print(len(R),C)
for f,(a,b) in R:
    if a[0]==0!=b[0] or b[0] not in(0,2,3) or (a[0]==0)!=(b[0]==0): print(f.split('NewLang_Compiler/')[1],a[0],b[0],b[1][-120:], a[1][-110:])
