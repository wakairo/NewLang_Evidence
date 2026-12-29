import subprocess,sys,time,os,resource
b=sys.argv[1]
for f in sys.argv[2:]:
    t=time.time(); p=subprocess.Popen(['timeout','100',b,'--check',f],stdout=subprocess.DEVNULL,stderr=open('/tmp/p/err','w')); _,st,ru=os.wait4(p.pid,0); p.returncode=0
    e=open('/tmp/p/err').read().splitlines()
    print(os.path.basename(f),os.waitstatus_to_exitcode(st),round(time.time()-t,2),'s',ru.ru_maxrss>>10,'MB',e[0][:200] if e else '')
