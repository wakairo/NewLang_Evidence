import subprocess,resource,sys,os
def lim(): resource.setrlimit(resource.RLIMIT_AS,(9<<30,9<<30))
e=dict(os.environ,LD_PRELOAD='/tmp/w/memsite2.so',MEMSITE_AT=sys.argv[1])
p=subprocess.Popen(sys.argv[2:],stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,preexec_fn=lim,env=e,text=True)
for l in p.stderr:
    if l.startswith('UNIQ'): print(l.strip())
    if 'width 536' in l: p.kill(); break
