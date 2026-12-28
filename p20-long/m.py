import subprocess,sys,time,resource,os
for f in sys.argv[2:]:
    t=time.time(); p=subprocess.Popen([sys.argv[1],'--check',f],stderr=subprocess.PIPE,text=True); e=p.stderr.read(); _,st,ru=os.wait4(p.pid,0)
    print(f'{f:16} {time.time()-t:.2f}s {ru.ru_maxrss//1024}MB',e[:170].strip() or 'ok')
