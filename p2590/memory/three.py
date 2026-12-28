import sys,os,subprocess,time,re,resource,glob
from multiprocessing import Pool
X=sys.argv[1].split(',')
def one(a):
    x,f=a; t=time.time(); p=subprocess.Popen(['./'+x,'--check',f],stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,preexec_fn=lambda:(resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30)),resource.setrlimit(resource.RLIMIT_CPU,(150,150))))
    e=p.stderr.read().decode(); _,s,u=os.wait4(p.pid,0); m=re.search(r':(\d+:\d+)-\S+ error.*?\[(.*?)\]',e) or re.search(r'()(P3-OUT-OF-MEMORY)',e)
    return os.waitstatus_to_exitcode(s),round(u.ru_utime+u.ru_stime,2),u.ru_maxrss//1024,m and ' '.join(m.groups()) or ''
if __name__=='__main__':
    F=sorted(sum((glob.glob(g) for g in sys.argv[2:]),[])); J=[(x,f) for f in F for x in X]
    R=Pool(3).map(one,J,1); n=len(X); T=[[0,0,0] for _ in X]
    for i,f in enumerate(F):
        r=R[i*n:i*n+n]; print(os.path.basename(f),*r,'' if len({(a[0],a[3]) for a in r[-2:]})==1 else 'DIFFERENT',flush=True)
        for k,a in enumerate(r): T[k][0]+=a[0]==0; T[k][1]+=a[1]; T[k][2]=max(T[k][2],a[2])
    for x,t in zip(X,T): print(x,'accepted',t[0],'seconds',round(t[1],1),'most MB',t[2])
