"""noc.py TOOL(absent36|ownlost36) COMPILER STEP : accepted by --check but no C from `newlangc FILE`"""
import sys,subprocess,importlib,collections
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'/tmp/o/f36/f2665'); T,K,n=sys.argv[1],sys.argv[2],int(sys.argv[3]); sys.argv=[T]
M=importlib.import_module(T)
def one(c):
    try: s=M.text(c)
    except Exception as e: return 'ERR '+repr(e)[:80],None
    if subprocess.run([K,'--check','/dev/stdin'],input=s,capture_output=True,text=True).returncode: return 'refused',s
    q=subprocess.run([K,'/dev/stdin'],input=s,capture_output=True,text=True); return ('C' if q.returncode==0 else 'NO C '+q.stderr[:90]),s
with ThreadPoolExecutor(4) as e: R=list(e.map(one,M.L[::n]))
c=collections.Counter(r[0] for r in R); print(T,K,len(R),c.most_common(5))
for r in R:
    if r[0].startswith('NO C'): print(r[1]); break
