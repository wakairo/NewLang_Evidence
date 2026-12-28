import subprocess,glob,sys,time
from concurrent.futures import ThreadPoolExecutor
F=sorted(set(glob.glob('/tmp/p20/s/**/*.nl',recursive=True)))+[f'/tmp/p20/ord/{x}-300.nl' for x in('packet','report','fixed')]+['/tmp/p20/gl/straight-200-ok.nl','/tmp/p20/ord/chain-500.nl']
def r(f):
    t=time.time(); p=subprocess.run([sys.argv[1],f],capture_output=True); return f,p.returncode,p.stderr,time.time()-t
with ThreadPoolExecutor(2) as p: R=list(p.map(r,F))
bad=[x for x in R if x[1] not in(0,1,3,4) or b'runtime error' in x[2] or b'Sanitizer' in x[2] or b'ssertion' in x[2]]
print(sys.argv[1],len(R),'bad',len(bad)); [print(x[0],x[1],x[2][-300:]) for x in bad[:5]]
for x in sorted(R,key=lambda x:-x[3])[:4]: print(x[0][12:],round(x[3],1))
