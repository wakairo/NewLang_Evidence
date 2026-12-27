# doubtrand.py で差が出たプログラムの、通るようになる腕に、実際に入る入力があるかを interp.py で全部試す
import sys,itertools,re; sys.path.insert(0,'/home/user/NewLang_Evidence/f2570')
from doubtrand import gen,one
from interp import M
from concurrent.futures import ProcessPoolExecutor
def reach(s):
    s,a,f,c,fc=one(s)
    if a==c and a==f: return s,None,a
    t=gen(s).replace('loan_read(q0) { |z| read(z) }','q0'); i=t.rindex(') { ',0,t.rindex('} else { usize(0) }')); 
    i=t.index('let w = q0; if (')+len('let w = q0; if ('); j=t.index(') { ',i); t=t[:j]+') { usize(777777) } else { usize(0) } }\nfn main() -> unit { unit }\n'
    m=M(t)
    for n,mm,k,c1,d,b in itertools.product(range(0,8),range(0,8),range(0,3),(0,1),(0,1),(0,)):
        r=m.run('f',[(n,'usize'),(mm,'usize'),(k,'usize'),bool(c1),bool(d),(b,'u8')])
        if r[0]=='値' and (r[1][0] if isinstance(r[1],tuple) else r[1])==777777: return s,(n,mm,k,c1,d),a
    return s,False,a
with ProcessPoolExecutor(4) as ex:
    R=[x for x in ex.map(reach,range(8000,10000),chunksize=20)]
d=[x for x in R if x[1] is not None]; L=[x for x in d if x[1]]
print('差',len(d),'届く腕',len(L),L[:3]); L and print(gen(L[0][0]))
