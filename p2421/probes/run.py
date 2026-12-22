import subprocess as s,sys,os,concurrent.futures as cf
N=sys.argv[1]; tag=sys.argv[2]; files=sys.argv[3:]
def one(f):
    b=f"/tmp/w/out/{tag}-"+os.path.basename(f)[:-3]; os.makedirs('/tmp/w/out',exist_ok=True)
    r=s.run([N,'--check',f],capture_output=True,text=True); c=r.returncode; e=n='-'; m=r.stderr+r.stdout
    if c==0:
        r=s.run([N,f],capture_output=True,text=True); e=r.returncode; m=r.stderr
        if e==0:
            open(b+'.c','w').write(r.stdout); n=''
            for a in (['-O0'],['-O2'],['-O1','-fsanitize=address,undefined']):
                g=s.run(['gcc-13','-std=c17','-Wall','-Wextra','-Wpedantic','-Werror',*a,b+'.c','-o',b],capture_output=True,text=True)
                if g.returncode: n+='CC! '; m=g.stderr
                else:
                    x=s.run([b],capture_output=True,text=True); n+=f'{x.returncode} '; m+=x.stderr
                    os.unlink(b)
    k=[l for l in m.splitlines() if 'error' in l.lower() or 'assert' in l]
    return f"{os.path.basename(f)[:-3]:34} check={c} c17={e} run={n} {(k or [''])[0][-170:]}"
with cf.ThreadPoolExecutor(4) as p:
    for l in p.map(one,files): print(l)
