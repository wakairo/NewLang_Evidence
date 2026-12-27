import subprocess,sys,time,resource,os
def run(cmd,t=120):
    s=time.time()
    p=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,preexec_fn=lambda:resource.setrlimit(resource.RLIMIT_AS,(6<<30,6<<30)))
    try: o,_=p.communicate(timeout=t)
    except subprocess.TimeoutExpired: p.kill(); o,_=p.communicate(); o=b"TIMEOUT "+o
    return p.returncode,o.decode(errors='replace'),time.time()-s
if __name__=='__main__':
    r,o,t=run(['bash','-c','"$@"; r=$?; grep VmHWM /proc/self/status >/dev/null; exit $r','_']+sys.argv[1:])
    mb=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss//1024
    print(f"rc={r} {t:.2f}s {mb}MB {o[:300]}")
