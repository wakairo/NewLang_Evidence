"""r1 is i on one way and j on the other. Only i is known to be at most m. Is m - r1 refused however many choices follow?"""
from ret2 import *
def prog(n,bad,kind='mix',swap=False,use="let w = m - r1;"):
    t=make(n,bad,kind,rel=True,swap=swap)
    i=t.index("let z = loan_read(arr)");j=t.index("\n",i);t=t[:i]+use+t[j:]
    t=t.replace("if (m <= usize(6)) { if (i < m) {","if (m <= usize(6)) { if (i <= m) {")
    k=t.index("fn main() -> unit")
    return t[:k]+"fn some() -> usize { if (chance()) { usize(1) } else { usize(5) } }\nfn main() -> unit { let i = some(); let j = some(); let m = some(); go(i, j, m) }\n"
if __name__=='__main__':
    for kind in sys.argv[1].split(','):
        for bad,sw in((0,0),(1,0),(1,1)):
            for n in(1,2,5,8):
                print(kind,'BAD' if bad else 'GOOD',sw,n,[x[:4] for x in run(prog(n,bad,kind,sw),'01')],flush=True)
