import subprocess,sys,os,collections
from concurrent.futures import ThreadPoolExecutor
fs=[f for l in sys.argv[2:] for f in open(l).read().split()]
def r(a):
    b,cap,f=a; e=dict(os.environ); e.pop('CAP',0)
    if cap: e['CAP']=cap
    p=subprocess.Popen([b,'--check',f],stdout=-3,stderr=-3,env=e); _,s,u=os.wait4(p.pid,0); p.returncode=0
    return f,os.waitstatus_to_exitcode(s),u.ru_utime+u.ru_stime
D='/home/user/w/d18/'; M=None
for c in ['main']+sys.argv[1].split(','):
    with ThreadPoolExecutor(3) as x: R=list(x.map(r,[(D+('b21' if c=='main' else 'stat')+'/newlangc','' if c in('main','0') else c,f) for f in fs]))
    M=M or R; q=sorted(((n[2]/m[2],os.path.basename(m[0])) for m,n in zip(M,R) if m[2]>.4),reverse=True)
    print(c,'ok %.1f'%sum(t for _,s,t in R if not s),'refused %.1f'%sum(t for _,s,t in R if s),'diff',sum(m[1]!=n[1] for m,n in zip(M,R)),['%.2f %s'%x for x in q[:4]],flush=True)
