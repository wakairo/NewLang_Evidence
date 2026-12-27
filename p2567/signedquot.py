"""signedquot.py NEWLANGC [BASE]: every small guard before a signed quotient and the product after it, on i8.
Each accepted function runs in a model on 19 values of each of x, y and a; what leaves the type is a false acceptance."""
import itertools,subprocess,sys,collections
from concurrent.futures import ThreadPoolExecutor
V=[-128,-127,-100,-64,-11,-3,-2,-1,0,1,2,3,5,11,12,63,64,126,127]
def div(a,b):
    if b==0 or (a==-128 and b==-1): return None
    q=abs(a)//abs(b); return q if (a<0)==(b<0) else -q
def fit(v): return v if v is not None and -128<=v<=127 else None
GX=[('',lambda x:True),('i8(0) <= x',lambda x:x>=0),('i8(0) < x',lambda x:x>0)]
GY=[('y != i8(0)',lambda y:y!=0),('i8(0) < y',lambda y:y>0),('y < i8(0)',lambda y:y<0),('i8(1) < y',lambda y:y>1)]
GA=[('',lambda a:True),('i8(0) <= a',lambda a:a>=0),('i8(0) < a',lambda a:a>0)]
D=[('a',lambda a:a),('i8(127)',lambda a:127),('i8(100)',lambda a:100)]
C=[('x <= q',lambda x,q:x<=q),('x < q',lambda x,q:x<q),('q <= x',lambda x,q:q<=x)]
E=[('x * y',lambda x,y,a,d:x*y),('let p = y * x; %D - p',None),('let p = x * y; p - i8(1)',lambda x,y,a,d:None),('let p = x * y; i8(1) - p',None)]
def val(e,x,y,a,d):
    p=fit(x*y)
    if p is None: return None
    return [p,fit(d-p),fit(p-1),fit(1-p)][e]
def cases():
    for gx,gy,ga,d,c,e in itertools.product(GX,GY,GA,D,C,range(4)):
        g=[t for t,_ in (gx,gy,ga) if t]
        yield (f"fn f(x: i8, y: i8, a: i8) -> i8 {{ if ({' && '.join(g)}) {{ let q = {d[0]} / y; if ({c[0]}) {{ {E[e][0].replace('%D',d[0])} }} else {{ i8(0) }} }} else {{ i8(0) }} }}\nfn main() -> unit {{ unit }}\n",gx[1],gy[1],ga[1],d[1],c[1],e)
def ok(nl,t):
    r=subprocess.run([nl,'--check','/dev/stdin'],input=t,capture_output=True,text=True); return r.returncode==0
def one(z):
    t,gx,gy,ga,d,c,e=z; right=True
    for x,y,a in itertools.product(V,V,V):
        if gx(x) and gy(y) and ga(a):
            q=div(d(a),y)
            if q is None or (c(x,q) and val(e,x,y,a,d(a)) is None): right=False; break
    return right,[ok(nl,t) for nl in sys.argv[1:]],t
if __name__=='__main__':
    n=collections.Counter(); bad=[]; miss=[]
    with ThreadPoolExecutor(4) as p:
        for right,oks,t in p.map(one,cases()):
            n[(right,*oks)]+=1
            if oks[0] and not right: bad.append(t)
            if right and not oks[0]: miss.append(t)
    print('(right, accepted by each):',sorted(n.items())); print('FALSE',len(bad),*bad[:2])
    for t in miss[:400:25]: print(t.split('\n')[0])
