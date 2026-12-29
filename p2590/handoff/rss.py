# rss.py EXE FILE... : exit, seconds, peak MB, first diagnostic
import sys,os,time,subprocess,resource,re
for f in sys.argv[2:]:
    t=time.time(); p=subprocess.Popen([sys.argv[1],'--check',f],stdout=subprocess.DEVNULL,stderr=subprocess.PIPE); e=p.stderr.read().decode(); _,st,ru=os.wait4(p.pid,0)
    m=re.search(r':(\d+:\d+)-\S+ error.*?\[(.*?)\]',e)
    print(os.path.basename(f),os.waitstatus_to_exitcode(st),f'{time.time()-t:.2f}s',f'{ru.ru_maxrss/1024:.0f}MB',m and m.groups(),flush=True)
