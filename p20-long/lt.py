import sys,re,time,subprocess
src=open('/tmp/p20/a/tests/p2567/long.py').read(); src=src[:src.index('\ndef answer(')]; sys.argv=[sys.argv[0]]+sys.argv[1:]; g={}; exec(src,g)
from concurrent.futures import ThreadPoolExecutor
def r(k):
    s,n=k; t=g['SHAPES'][s](n); a=time.time(); p=subprocess.run([g['newlangc'],'/dev/stdin'],input=t,capture_output=True,text=True); return time.time()-a,s,n,p.returncode,p.stderr[:110]
with ThreadPoolExecutor(2) as p: R=sorted(p.map(r,[(s,n) for s in g['SHAPES'] for n in g['SIZES']]),reverse=True)
print(sum(x[0] for x in R)); [print(round(x[0],1),*x[1:]) for x in R[:7]]
