"""Shrink a program by lines while CHECK accepts and C17 refuses.  usage: ddmin.py COMPILER FILE"""
import subprocess,sys,os,tempfile
B,f=sys.argv[1:];d=tempfile.mkdtemp();E_=dict(os.environ,NLSUP='30')
def bad(L):
    p=d+'/p.nl';open(p,'w').write('\n'.join(L)+'\n')
    if subprocess.run([B,'--check',p],capture_output=True).returncode:return False
    q=subprocess.run([B,p],capture_output=True,env=E_);return q.returncode!=0 and b'V1-BACKEND' in q.stderr
L=open(f).read().split('\n');assert bad(L)
n=len(L)//2
while n:
    i=0;hit=False
    while i<len(L):
        if bad(L[:i]+L[i+n:]):L=L[:i]+L[i+n:];hit=True
        else:i+=1
    # also matched ranges
    if n==1:
        for i in range(len(L)):
            for j in range(len(L)-1,i,-1):
                if j<len(L) and i<len(L) and bad(L[:i]+L[j+1:]):L=L[:i]+L[j+1:];hit=True
        if hit:continue
    n//=2
print('\n'.join(L))
