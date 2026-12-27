"""emit.py NEWLANGC FILE...: write C, compile with gcc-14 -O1 and run."""
import sys,os,subprocess,time
sys.path.insert(0,'/tmp/m');from me import run
from concurrent.futures import ThreadPoolExecutor
def one(f):
    o='/tmp/m/cc/'+os.path.basename(f)+'.c'
    p=subprocess.run([sys.argv[1],f],capture_output=True)
    r=run(sys.argv[1],f,())
    d={k:v for k,v in r.items() if v and k!='text'}
    if p.returncode: return f,d,p.stderr.decode()[-200:]
    open(o,'wb').write(p.stdout)
    q=subprocess.run(['gcc-14','-std=c17','-w','-O1',o,'-o',o+'.x'],capture_output=True,text=True)
    return f,d,len(p.stdout),q.returncode or ('ran',subprocess.run([o+'.x'],capture_output=True).returncode),q.stderr[-200:]
with ThreadPoolExecutor(2) as x:
    for r in x.map(one,sys.argv[2:]): print(*r,flush=True)
