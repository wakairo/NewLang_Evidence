import subprocess,os,time,tempfile,glob,sys,collections
from concurrent.futures import ThreadPoolExecutor
F=sorted(glob.glob('/tmp/t21/sets/good/*/*.nl'))
def run(b,f):
    s=open(f).read()
    with tempfile.TemporaryDirectory() as d, open(d+'/e','w+') as e:
        a=['--emit-c-library','l'] if 'export(c)' in s else ['--emit-c17-to','o.c']
        t=time.time(); p=subprocess.Popen(['/tmp/s19/'+b,*a,f],cwd=d,stdout=-3,stderr=e,env=dict(os.environ,NL_STAT='1')); _,st,u=os.wait4(p.pid,0); p.returncode=0; e.seek(0); w=[l for l in e.read().split('\n') if l.startswith('TOLD')]
        return os.waitstatus_to_exitcode(st),time.time()-t,u.ru_maxrss/1024,w[0] if w else 'none',sum(os.path.getsize(d+'/'+x) for x in os.listdir(d) if x.endswith('.c'))
with ThreadPoolExecutor(2) as x: R=list(x.map(lambda f:(f,[run(b,f) for b in('z8','wn','w0')]),F))
for i,n in enumerate(('z8','wn','w0')):
    ok=[r for r in R if all(q[0]==0 for q in r[1])]
    print(n,len(ok),'sec %.1f'%sum(r[1][i][1] for r in ok),'MB max %.0f'%max(r[1][i][2] for r in ok),'over 256 MB',sum(r[1][i][2]>256 for r in ok),'over 1024',sum(r[1][i][2]>1024 for r in ok),collections.Counter(r[1][i][3].split()[1] if r[1][i][3]!='none' else 'none' for r in ok),'C bytes',sum(r[1][i][4] for r in ok))
for f,q in R:
    if q[0][0]==0 and (q[0][1]>1 or q[0][2]>256): print(f[17:],' | '.join('%.2fs %.0fMB %s'%(a[1],a[2],a[3]) for a in q[:2]))
