import subprocess,sys,os,time
D='/home/user/w/d18/'
bins=sys.argv[1].split(','); fs=sys.argv[2:]
def r(b,f):
    p=subprocess.Popen([b if '/' in b else D+b+'/newlangc','--check',f],stdout=-3,stderr=-3); _,s,u=os.wait4(p.pid,0); p.returncode=0; return u.ru_utime+u.ru_stime
for f in fs:
    T=[min(r(b,f) for _ in range(3)) for b in bins]; print(os.path.basename(f),*('%.3f'%t for t in T),*('%.2f'%(t/T[0]) for t in T[1:]),flush=True)
