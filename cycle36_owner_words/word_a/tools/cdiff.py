import sys,subprocess,difflib
from concurrent.futures import ThreadPoolExecutor
A,B,L=sys.argv[1:4]; n=int(sys.argv[4]) if len(sys.argv)>4 else 3
def one(f): return f,[subprocess.run([x,f],capture_output=True,text=True,errors='replace').stdout for x in(A,B)]
k=0
with ThreadPoolExecutor(8) as e:
    for f,(a,b) in e.map(one,open(L).read().split()):
        if a!=b:
            k+=1
            if k<=n: print('##',f); print('\n'.join(list(difflib.unified_diff(a.split('\n'),b.split('\n'),lineterm='',n=1))[:40]))
print(k)
