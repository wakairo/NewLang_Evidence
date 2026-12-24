import subprocess,sys,glob,os,tempfile
from concurrent.futures import ThreadPoolExecutor
A,B=sys.argv[1:3]
fs=sorted(glob.glob('/home/user/NewLang_Compiler/**/*.nl',recursive=True))
def r(*c):
    try: p=subprocess.run(c,capture_output=True,timeout=60); return p.returncode,p.stdout,p.stderr
    except subprocess.TimeoutExpired: return -9,b'',b'timeout'
def one(f):
    a=r(A,f); b=r(B,f)
    if a==b: return None
    if a[0]==0 and b[0]==0: return f,'BOTH-OK-C-DIFFERS',''
    d=lambda x:x[2].split(b'\n')[0].decode()[-150:]
    if b[0]!=0: return f,'NOWREJECT' if a[0]==0 else 'DIAG',d(a)+' => '+d(b)
    out=[]
    ca=r(A,'--check',f)[0]
    with tempfile.TemporaryDirectory() as t:
        open(t+'/x.c','wb').write(b[1])
        for o in('-O0','-O2'):
            c=r('gcc-14','-std=c17','-pedantic-errors','-Wall','-Wextra','-Werror','-fsanitize=undefined','-fno-sanitize-recover=all',o,t+'/x.c','-o',t+'/x')
            out.append(c[0] or r(t+'/x')[0]); 
            if c[0]: out.append(c[2][:200])
    return f,'NEWOK',f'basecheck={ca} native={out} was {d(a)}'
with ThreadPoolExecutor(3) as p:
    n={}
    for x in p.map(one,fs):
        if x: n[x[1]]=n.get(x[1],0)+1; print(x[1],x[0].replace('/home/user/NewLang_Compiler/',''),x[2],flush=True)
print(len(fs),n)
