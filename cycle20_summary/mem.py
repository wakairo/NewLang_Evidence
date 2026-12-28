import subprocess,resource,sys,os
D='/home/user/w/d18/'
for f in sys.argv[1:]:
    for nc,m in(('c19','--check'),('s96','--check'),('s96','--audit-summaries')):
        pid=os.fork()
        if not pid:
            n=os.open('/dev/null',1); os.dup2(n,1); os.dup2(n,2); os.execv(D+nc+'/newlangc',['newlangc',m,f])
        _,st,ru=os.wait4(pid,0); print(os.path.basename(f),nc,m,os.waitstatus_to_exitcode(st),round(ru.ru_utime+ru.ru_stime,1),'s',ru.ru_maxrss//1024,'MB',flush=True)
