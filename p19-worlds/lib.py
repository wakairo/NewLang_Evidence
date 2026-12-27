import subprocess,os,time,re,sys,tempfile
def run(x,f,lib,env={}):
    with tempfile.TemporaryDirectory() as d:
        t=time.time(); p=subprocess.Popen([os.path.abspath(x),*(['--emit-c-library',d+'/o'] if lib else ['--check']),f],stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,env=dict(os.environ,**env)); e=p.stderr.read().decode(); _,s,r=os.wait4(p.pid,0)
        return f"{(re.findall(r'\[([A-Z0-9-]+)\]',e) or ['ok'])[0]} {time.time()-t:.1f}s {r.ru_maxrss//1024}MB"
for f in sys.argv[1:]:
    for l in(0,1): print(os.path.basename(f),'C' if l else 'check',run('nl_m',f,l),'|',run('nl_g',f,l),flush=True)
