"""来ない腕の注意が、基準と候補で違う物を数える。python3 notediff.py 種 本数 基準 候補…（toldfuzz.py の乱数）"""
import sys,re,subprocess,tempfile,collections
from concurrent.futures import ProcessPoolExecutor
import toldfuzz
def prog(s):
    got=[]
    class R: returncode=3; stdout=''; stderr=''
    old=toldfuzz.subprocess.run; toldfuzz.subprocess.run=lambda a,**k:(got.append(open(a[-1]).read()),R())[1]
    try: toldfuzz.one(('x',None,s))
    finally: toldfuzz.subprocess.run=old
    return got[0]
def one(j):
    s,K=j; t=prog(s); o=[]
    with tempfile.NamedTemporaryFile('w',suffix='.nl') as h:
        h.write(t); h.flush()
        for k in K: q=subprocess.run([k,'--check',h.name],capture_output=True,text=True); o.append((q.returncode,re.findall(r':(\d+:\d+-\d+:\d+): note\[UNENTERED-ARM\]: this is (\w+)',q.stderr)))
    return s,o,t
if __name__=='__main__':
    s,n,K=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3:]; c=collections.Counter()
    with ProcessPoolExecutor(4) as e:
        for s,o,t in e.map(one,[(s+i,K) for i in range(n)],chunksize=20):
            c['通る']+=not o[0][0]; c['注意のある物']+=bool(o[0][1])
            for i,(r,w) in enumerate(o[1:]):
                a,b=set(o[0][1]),set(w)
                if a-b: c[i,'消える']+=1; print(i,s,'消える',a-b)
                if b-a: c[i,'増える']+=1; print(i,s,'増える',b-a)
                if a==b and w!=o[0][1]: c[i,'順だけ']+=1
    print(dict(c))
