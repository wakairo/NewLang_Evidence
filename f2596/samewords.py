"""toldfuzz.py のプログラムで、診断とCを基準と1字ずつ比べる。python3 samewords.py 種 本数 基準 候補"""
import sys,subprocess,tempfile,collections,random
from concurrent.futures import ProcessPoolExecutor
import os; E=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
def one(j):
    src,s=j; import io,contextlib
    sys.path[:0]=[E+'f2596',E+'f2591']
    import toldfuzz
    got=[]
    class R:
        returncode=3; stdout=''; stderr=''
    def fake(a,**k): got.append(open(a[-1]).read()); return R()
    old=toldfuzz.subprocess.run; toldfuzz.subprocess.run=fake
    try: toldfuzz.one(('x',None,s))
    finally: toldfuzz.subprocess.run=old
    t=got[0]
    if src: # 2本をつないで、断る関数が途中と最後に来る形
        t=t.replace('fn main() -> unit { unit }','fn last(n: usize) -> usize { usize(%d) - n }\nfn mid(n: usize) -> usize { last(n) + usize(1) }\nfn main() -> unit { unit }'%(s%5))
        if s%2: a=t.index('fn last'); b=t.index('fn main'); t=t[a:b]+t[:a]+t[b:]
    with tempfile.NamedTemporaryFile('w',suffix='.nl') as h:
        h.write(t); h.flush(); q=[old([k,h.name],capture_output=True,text=True) for k in sys.argv[3:5]]
    x,y=[(z.returncode,z.stderr,z.stdout) for z in q]
    return s,x==y,x[0],y[0],x[1][-200:],y[1][-200:],t
if __name__=='__main__':
    c=collections.Counter(); n=0
    with ProcessPoolExecutor(4) as ex:
        for s,e,a,b,p,q,t in ex.map(one,[(i%2,i) for i in range(int(sys.argv[1]),int(sys.argv[1])+int(sys.argv[2]))],chunksize=20):
            c[e,a,b]+=1
            if not e and n<4: n+=1; print(s,a,b,p,q); a!=b and print(t)
    print(c)
