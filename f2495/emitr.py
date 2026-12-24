# 受理したものを C17 にして ASan/UBSan で実行。CHECK 0 なのに C17 が出ない例も数える。
import rfz2,rfz,collections,sys; from lib import *
base=rfz.G.__mro__[1]
def j(s):
    src,ev=(rfz.G if s%2 else base)(s).build(); p=f'/tmp/w/r/e{s}'; open(p+'.nl','w').write(src)
    if run([F,'--check',p+'.nl']).returncode: os.remove(p+'.nl'); return None
    r=run([F,'--emit-c17-to',p+'.c',p+'.nl'])
    if r.returncode: return 'noemit '+diag(r)[:70],s
    q=run(['gcc-14','-std=c17','-O1','-fsanitize=address,undefined','-fno-sanitize-recover=all',p+'.c','-o',p]); 
    if q.returncode: return 'cc',s
    x=run([p]); [os.remove(p+e) for e in ('','.c','.nl')]
    return ('run ok' if x.returncode==0 else 'assert' if 'assertion' in x.stderr else 'BAD '+x.stderr[:80]),s
with cf.ProcessPoolExecutor(4) as ex: R=[x for x in ex.map(j,range(5000000,5001600),chunksize=8) if x]
c=collections.defaultdict(list)
for k,s in R: c[k].append(s)
for k,v in c.items(): print(len(v),k,v[:3])
