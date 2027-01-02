import sys,subprocess,collections
b=sys.argv[1]; sys.argv=['x','gcc-14','none',b]; sys.path.insert(0,'/home/user/w/wt_s3/tests/p2596')
import links as L
def r(t):
    q=subprocess.run([b,'--check','/dev/stdin'],input=t,capture_output=True,text=True); return q.returncode,q.stderr[:170]
bad=0;C=collections.Counter()
for n,t in L.ACCEPTED.items():
    c,e=r(t)
    if c: bad+=1; print('ACC',n,e.split('\n')[0]) if bad<40 else 0
for n,(t,k) in L.REFUSED.items():
    c,e=r(t); C[e[e.find('['):e.find(']')+1]]+=1
    if c!=3 or (k and '['+k not in e): print('REF',n,c,k,e)
import re
for n,(t,k) in L.REFUSED.items():
    c,e=r(t)
    if "UNKNOWN-PROV" in e: print(n)
print(len(L.ACCEPTED),len(L.REFUSED),'acc refused',bad,C)
