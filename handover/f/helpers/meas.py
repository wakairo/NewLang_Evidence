import os,time,sys
G='/tmp/w/goal/'; V=dict(a.split('=') for a in sys.argv[1:])
for f in sorted(os.listdir(G)):
    if not f.endswith('.nl'): continue
    o=[]
    for k,x in V.items():
        p=os.fork()
        if not p:
            n=os.open('/dev/null',1); os.dup2(n,1); os.dup2(n,2); os.execv(x,[x,'--check',G+f])
        _,s,u=os.wait4(p,0); o.append(f'{k}:{os.waitstatus_to_exitcode(s)} {u.ru_utime+u.ru_stime:.1f}s {u.ru_maxrss//1024}MB')
    print(f,' | '.join(o),flush=True)
