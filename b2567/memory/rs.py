import subprocess,resource,sys,os,time
def lim(): resource.setrlimit(resource.RLIMIT_AS,(12<<30,12<<30))
e=dict(os.environ)
if len(sys.argv)>1 and sys.argv[1]!='-': e['MEMSITE']=sys.argv[1]; e['LD_PRELOAD']='/tmp/w/memsite.so'
t=time.time(); p=subprocess.Popen(sys.argv[2:],stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,preexec_fn=lim,env=e); err=p.stderr.read(); _,st,ru=os.wait4(p.pid,0)
print(os.waitstatus_to_exitcode(st),round(time.time()-t,2),'s',ru.ru_maxrss//1024,'MB',err.decode()[:160])
