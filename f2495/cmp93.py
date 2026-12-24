# 生成器 fz/fz2/fz3 の例を2つのcompilerで比べる。NEW=受理が広がった例だけnativeまで流す。使い方: python3 cmp93.py 生成器 開始 終了 新 旧
import sys,importlib,collections,os,time
from lib import *
mod=importlib.import_module(sys.argv[1]); a,b=map(int,sys.argv[2:4]); NEW,OLD=sys.argv[4:6]
T0=time.time(); LIM=float(os.environ.get('SEC','45'))
def chk(c,p): r=run([c,'--check',p]); m=re.search(r'\[([\w-]+)\]',r.stderr); return r.returncode,m.group(1) if m else '',r.stderr
def j(s):
    if time.time()-T0>LIM: return s,'skip','','',''
    src,bad=mod.G(s).build(); p=f'/tmp/w/r/c{os.getpid()}.nl'; open(p,'w').write(src)
    n=chk(NEW,p)
    if n[0]==0 or n[1]=='CONTROL-PATH-LIMIT' or n[0] not in(0,3): o=chk(OLD,p)
    else: o=(n[0],'-','')
    os.remove(p); x=''
    if n[0]==0 and o[0] and not bad:
        x=mod.job(s)[1]
    return s,bool(bad),f'{n[0]}{n[1]}'if n[0]==0 or n[1]=='CONTROL-PATH-LIMIT' or n[0] not in(0,3) else 'refuse',o[1],x
with cf.ProcessPoolExecutor(4) as ex: R=list(ex.map(j,range(a,b),chunksize=8))
print(sys.argv[1:4],round(time.time()-T0),'s')
for k,v in collections.Counter(x[1:] for x in R).most_common(): print(v,*k)
print('FALSEACCEPT',[x[0] for x in R if x[1] is True and x[2]=='0'][:8],'CRASH',[x[0] for x in R if x[2] not in('0','refuse','3CONTROL-PATH-LIMIT','')][:5])
