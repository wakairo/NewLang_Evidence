import fz,os
import fz2,fz3
from lib import *
import collections
mod,name=(fz3,'nest') if sys.argv[1]=='n' else (fz2,'fz2')
def j(s):
    src,bad=mod.G(s).build(); p=f'/tmp/w/r/s{s}.nl'; open(p,'w').write(src); r=run(['/tmp/bsmall/newlangc','--check',p]); os.remove(p)
    c=re.search(r'\[([\w-]+)\]',r.stderr); return s,bool(bad),r.returncode,c.group(1) if c else '','DIFF' if 'DIFF' in r.stderr else ''
a,b=map(int,sys.argv[2:4])
with cf.ProcessPoolExecutor(4) as ex: R=list(ex.map(j,range(a,b),chunksize=16))
for k,v in collections.Counter(x[1:] for x in R).most_common(): print(v,*k)
print('FALSEACCEPT',[x[0] for x in R if x[1] and x[2]==0][:5],'DIFF',[x[0] for x in R if x[4]][:5])
