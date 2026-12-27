import subprocess,glob,os,collections,hashlib
from concurrent.futures import ThreadPoolExecutor
F=sorted(set(glob.glob('/tmp/p18/src/tests/**/*.nl',recursive=True)+glob.glob('/home/user/w/p2567/scale/[ctw]*.nl')))
def go(exe,mode,f,t):
    d=f'/tmp/p18/o/{t}'; os.makedirs(d,exist_ok=True)
    for x in os.listdir(d): os.remove(f'{d}/{x}')
    r=subprocess.run([exe,mode,d+'/x',f] if 'lib' in mode else [exe,f],capture_output=True,cwd=d,timeout=100)
    return r.returncode,r.stdout,r.stderr,{x:open(f'{d}/{x}','rb').read() for x in sorted(os.listdir(d))}
def one(a):
    i,f=a; out=[]
    for m in ('--emit-c-library','c17'):
        x=go('/tmp/p18/off',m,f,f'{i}a'); y=go('/tmp/p18/pb/newlangc',m,f,f'{i}a')
        out.append((m,'same' if x==y else 'DIFF',x[0],bool(x[3])or len(x[1])>0))
        if x!=y: print(f,m)
    return out
c=collections.Counter()
with ThreadPoolExecutor(4) as p:
    for o in p.map(one,enumerate(F)): c.update(o)
for k,v in sorted(c.items(),key=str): print(v,k)
