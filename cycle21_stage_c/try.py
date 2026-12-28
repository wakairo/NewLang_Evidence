import subprocess,sys
from concurrent.futures import ThreadPoolExecutor
fs=[f for l in sys.argv[1:] for f in open(l).read().split()]
def r(f): return f,[tuple(map(int,l.split()[1:])) for l in subprocess.run(['/home/user/w/d18/stat/newlangc','--check',f],capture_output=True,text=True,errors='replace').stderr.split('\n') if l.startswith('TRY')]
P=[]
with ThreadPoolExecutor(3) as x:
    for f,L in x.map(r,fs): P+=[(w,t,p,f) for tell,p,w,t in L if tell]
for ok in(1,0):
    A=sorted(q for q in P if q[2]==ok); n=len(A); print('pass' if ok else 'refuse',n,'time',sum(q[1] for q in A)/1e6)
    for lim in(10**4,3*10**4,10**5,3*10**5,10**6,2*10**6,4*10**6): B=[q for q in A if q[0]>lim]; print('  over',lim,len(B),'time %.1f'%(sum(q[1] for q in B)/1e6), 'files',len({q[3] for q in B}))
