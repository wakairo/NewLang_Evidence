import glob,subprocess,sys,collections
from concurrent.futures import ThreadPoolExecutor
A,B=sys.argv[1:3]; fs=sorted(glob.glob('/tmp/trk/*.nl')+glob.glob('/tmp/pool/*.nl'))
def one(f):
    b=subprocess.run([B,'--check',f],capture_output=True,text=True)
    a=subprocess.run([A,'--check',f],capture_output=True,text=True); return f,a.returncode,b.returncode,(a.stderr.split('[')+[''])[1].split(']')[0]
c=collections.Counter(); g=[]
with ThreadPoolExecutor(6) as p:
    for f,a,b,d in p.map(one,fs):
        c[a,b]+=1
        if a and not b: g.append((f,d))
print(c); [print(*x) for x in g[:20]]
