import sys,subprocess,tempfile,collections,importlib; sys.path.insert(0,'.')
from concurrent.futures import ThreadPoolExecutor
K=sys.argv[1]; M=importlib.import_module(sys.argv[2]); n=int(sys.argv[3]); B=sys.argv[4] if len(sys.argv)>4 else None
chk=lambda k,s:subprocess.run([k,'--check','/dev/stdin'],input=s,capture_output=True,text=True).returncode
def run(i):
    s=M.text(M.L[i])
    if chk(K,s): return None
    if B and chk(B,s)==0: return None
    with tempfile.TemporaryDirectory() as d:
        open(d+'/a.nl','w').write(s); p=subprocess.run([K,'--emit-c-library',d+'/l',d+'/a.nl'],capture_output=True,text=True)
        if p.returncode: return 'Cにならない',i,p.stderr[:200]
        open(d+'/m.c','w').write('#include "l.h"\nint main(void){ for(int i=0;i<2;++i) { uint8_t b[4]; for(int j=0;j<4;++j) b[j]=1; for(int j=0;j<4;++j) go(i&1,j,b); } return 0; }\n')
        g=subprocess.run(['gcc-14','-w','-O0','-fsanitize=address,undefined','-fno-sanitize-recover','l.c','m.c','-o','x'],cwd=d,capture_output=True,text=True)
        if g.returncode: return '組めない',i,g.stderr[:200]
        q=subprocess.run(['./x'],cwd=d,capture_output=True,text=True); return ('動く',) if q.returncode==0 else ('止まる',i,q.stderr[:200])
with ThreadPoolExecutor(4) as e: R=[r for r in e.map(run,range(0,len(M.L),n)) if r]
print(collections.Counter(r[0] for r in R)); [print(r) for r in R if len(r)>1][:5] if 0 else print([r for r in R if len(r)>1][:4])
