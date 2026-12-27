# verdict, first diagnostic and C of every .nl against main; what differs is listed
import same,re,collections
from multiprocessing import Pool
code=lambda x:(re.findall(rb'\[([A-Z0-9-]+)\]',x) or [b'ok'])[0].decode()
def g(f):
    p=same.W+f;o=[]
    a=same.r('base/newlangc',p);b=same.r('b/newlangc',p)
    h=lambda x: re.sub(rb'[0-9a-f]{32,64}',b'H',x)
    if (a[0],h(a[1]),a[2])!=(b[0],h(b[1]),b[2]): return f,code(a[2]),code(b[2]),a[0],b[0]
if __name__=='__main__':
    with Pool(4) as P: R=[x for x in P.map(g,same.fs,8) if x]
    print(len(same.fs),len(R))
    for x in R: print(*x)
