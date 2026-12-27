# main / operators+diagnostics / search / all together: verdict, first code, C
import subprocess,re,sys,collections,glob
from multiprocessing import Pool
B={'main':'bm/newlangc','ops':'bd/newlangc','lim':'bn/newlangc','all':'bi2/newlangc'}
W='/home/user/w/wt_int2/'
fs=[W+f for f in subprocess.run(['git','ls-files','*.nl'],cwd=W,capture_output=True,text=True).stdout.split()]
fs+=sorted(glob.glob('tset/archive/**/*.nl',recursive=True))+sorted(glob.glob('f2560/**/*.nl',recursive=True))
def r(b,f):
    try: p=subprocess.run([b,f],capture_output=True,timeout=100)
    except subprocess.TimeoutExpired: return 124,'timeout',b''
    c=(re.findall(rb':(\d+):[^\n]*error\(\w+\)\[([A-Z0-9-]+)\]',p.stderr) or [(b'',b'ok')])[0]
    return p.returncode,b' '.join(c).decode(),re.sub(rb'[0-9a-f]{32,64}',b'H',p.stdout)
def g(f): return f,{k:r(v,f) for k,v in B.items()}
if __name__=='__main__':
    with Pool(4) as P: R=P.map(g,fs,8)
    n=collections.Counter()
    for f,x in R:
        m,o,l,a=(x[k] for k in ('main','ops','lim','all'))
        expect=[l] if o==m else [o] if l==m else [o] if o==l else []
        k='same' if a==m else 'as one' if a in expect else 'NEW'
        n[k]+=1
        if k=='NEW': print(f.replace(W,''),*(f"{q}={x[q][0]}:{x[q][1]}:{hash(x[q][2])%9999}" for q in x))
        if m[0]==0!=a[0]: print('LOST',f)
    print(len(fs),n)
