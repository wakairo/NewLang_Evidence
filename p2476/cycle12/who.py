import sys;sys.argv=['x'];sys.path.insert(0,'/tmp/w')
import table,hap2,flat_ as FL
from table import run
import concurrent.futures as cf
P=[(n,k,table.text(n,k)) for n,v in table.T.items() if v[0]=='ok' for k in(2,4,8)]+[('同じ関数で '+n,k,FL.H+FL.C+"fn main() -> unit { "+g(k)+" unit }\n") for n,g in FL.S.items() if n[:4]=='GOOD' for k in(2,4,8)]
import subprocess,os,re,threading
def one(p):
    f=f'/tmp/w/wh_{threading.get_ident()}.nl';open(f,'w').write(p[2]);o=[]
    for m,c in(('0',9**9),('1',9**9),('3',9**9),('3',1000),('3',500),('3',200),('3',100)):o.append('o' if subprocess.run(['/tmp/w/nl','--check',f],capture_output=True,env=dict(os.environ,NLPROTO=m,NLTRIALS=str(c))).returncode==0 else '-')
    return p[0],p[1],' '.join(o)
with cf.ThreadPoolExecutor(4) as ex:
    print('main 試作1 試作3 1000 500 200 100')
    for r in ex.map(one,P):print(*r)
