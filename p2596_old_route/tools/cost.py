"""cost.py OLD NEW LIST N MODE: user+system time and peak memory of both, alternating, one at a time, on N programs spread over LIST"""
import sys,os,resource,subprocess,tempfile,collections
A,B,L,N,M=sys.argv[1:]; fs=open(L).read().split(); fs=fs[::max(1,len(fs)//int(N))]
def run(b,f):
    c=[b,'--check',f] if M=='check' else [b,f]
    p=subprocess.Popen(c,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); _,s,u=os.wait4(p.pid,0); p.returncode=0
    return u.ru_utime+u.ru_stime,u.ru_maxrss
T=[0,0];R=[]
for f in fs:
    a=[9e9]*2;m=[0]*2
    for k in range(3):
        for i in((0,1) if k%2 else (1,0)):
            t,r=run((A,B)[i],f); a[i]=min(a[i],t); m[i]=max(m[i],r)
    T[0]+=a[0];T[1]+=a[1];R.append((a[1]/max(a[0],1e-3),a[0],a[1],m[1]/m[0],m[0],m[1],f))
print(M,len(fs),'programs, total time',*(f'{x:.2f}' for x in T),f'ratio {T[1]/T[0]:.2f}')
print('memory ratio, largest:',*(f'{r[3]:.2f} ({r[4]}->{r[5]} KB) {os.path.basename(r[6])}' for r in sorted(R,key=lambda r:-r[3])[:4]),sep='\n  ')
print('time ratio where old takes 20 ms or more, largest:',*(f'{r[0]:.2f} ({r[1]:.3f}->{r[2]:.3f}) {os.path.basename(r[6])}' for r in sorted((r for r in R if r[1]>=.02),key=lambda r:-r[0])[:4]),sep='\n  ')
