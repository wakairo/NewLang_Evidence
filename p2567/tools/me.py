import os,sys,subprocess,time,re
def run(c,f,args=('--check',),limit=120):
    t=time.time(); p=subprocess.Popen([c,*args,f],stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,env={**os.environ,'NODES':'1'})
    import threading; k=threading.Timer(limit,p.kill);k.start(); e=p.stderr.read().decode(); _,st,ru=os.wait4(p.pid,0);k.cancel();p.returncode=0
    n=re.search(r'nodes (\d+)',e); d=re.search(r'\[([A-Z0-9-]+)\]',e)
    return dict(rc=os.waitstatus_to_exitcode(st),s=round(time.time()-t,2),mb=ru.ru_maxrss//1024,nodes=n and int(n[1]),code=d and d[1],peak={a:int(b) for a,b in re.findall(r'peak (\w+)_count (\d+)',e) if int(b)>300},text='' if not d else [l for l in e.split('\n') if d[0] in l][0][-170:])
if __name__=='__main__':
    for f in sys.argv[2:]: print(os.path.basename(f),sum(1 for _ in open(f)),run(sys.argv[1],f))
