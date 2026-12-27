import subprocess,sys,time,os,resource
for f in sys.argv[1:]:
    for v in ('nl_5c','nl_B'):
        for mode in ('--check',None):
            t=time.time(); p=subprocess.Popen(['./'+v]+([mode] if mode else [])+[f],stdout=subprocess.DEVNULL,stderr=subprocess.PIPE); e=p.stderr.read(); _,s,r=os.wait4(p.pid,0)
            print(os.path.basename(f),v,mode or 'C',os.waitstatus_to_exitcode(s),f"{time.time()-t:.1f}s {r.ru_maxrss//1024}MB",[x for x in e.decode().splitlines() if 'error' in x][:1])
