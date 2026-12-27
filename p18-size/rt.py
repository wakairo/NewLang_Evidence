import sys,subprocess,resource,time,os
for f in 'calls-2x8 calls-3x5 web twice book'.split():
    for env in ({'NEWLANG_ANSWERS':'off'},{'XR':'1'}):
        t=time.time(); p=subprocess.Popen(['/tmp/p18/pb/newlangc','--check',f'/home/user/w/p2567/scale/{f}.nl'],stderr=subprocess.PIPE,env={**os.environ,**env},preexec_fn=lambda:resource.setrlimit(resource.RLIMIT_AS,(11<<30,11<<30)))
        e=p.stderr.read().decode(); _,st,ru=os.wait4(p.pid,0)
        print(f"{f:10} {'before' if 'NEWLANG_ANSWERS' in env else 'answers'} rc {os.waitstatus_to_exitcode(st)} {time.time()-t:.2f}s {ru.ru_maxrss//1024}MB",' | '.join(l[-110:] for l in e.splitlines()[:9]))
