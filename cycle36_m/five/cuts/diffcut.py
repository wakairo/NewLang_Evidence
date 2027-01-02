import subprocess,os,glob,concurrent.futures as F
fs=glob.glob('/tmp/p/adv/*/*.nl')+glob.glob('/tmp/p/ex/*.nl')+glob.glob('/tmp/p/m/*.nl')+glob.glob('/tmp/p/r/**/*.nl',recursive=True)
def r(a):
    k,f=a; x=subprocess.run(['/tmp/bcut/newlangc','--check',f],capture_output=True,env={**os.environ,'CUT':str(k)}); return x.returncode,x.stderr
with F.ThreadPoolExecutor(4) as x:
    base=list(x.map(r,[(0,f) for f in fs])); print(len(fs))
    for k in range(1,12):
        o=list(x.map(r,[(k,f) for f in fs])); d=[(os.path.basename(f),b[0],c[0]) for f,b,c in zip(fs,base,o) if b!=c]; print(k,len(d),'newly accepted',[q[0] for q in d if q[2]==0 and q[1]][:8])
