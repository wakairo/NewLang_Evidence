import subprocess,sys,time,os,resource
from concurrent.futures import ThreadPoolExecutor
D='/home/user/w/d18/'; fs=open(sys.argv[1]).read().split()
def r(b,f):
    t=time.time(); p=subprocess.Popen([D+b+'/newlangc','--check',f],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    _,s,u=os.wait4(p.pid,0); p.returncode=0
    return os.waitstatus_to_exitcode(s),u.ru_utime+u.ru_stime,u.ru_maxrss/1024
def g(f): return f,r('b21',f),r('k22',f)
with ThreadPoolExecutor(4) as x, open(sys.argv[2],'w') as O:
    for f,a,b in x.map(g,fs): O.write(f'{f} {a[0]} {a[1]:.3f} {a[2]:.0f} {b[0]} {b[1]:.3f} {b[2]:.0f}\n')
