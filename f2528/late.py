# 計算されなかった値の性質（余り・商は 0 < len を語る）を、早く抜けた出口の証明が使わないか。危険かどうかは解釈器が決める。python3 late.py newlangc…
import sys,os,itertools,collections
D=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[D,os.path.join(D,'../f2516')]
import loops
from interp import verdict
NZ='if (usize(0) < len(s)) { unit } else { return usize(0); };'
NZB='if (usize(0) < len(s)) { unit } else { break usize(0); };'
R={'rem':'let r = n % len(s);','via':'let q = n % len(s); let r = q / usize(2);','sub':'let q = n % len(s); let r = len(s) - usize(1) - q;'}
E='let e = read(element(s, k)); k'; U={'elem':E,'sub1':'let g = len(s) - usize(1); let h = g - k; k'}
def forms():
    for (rn,r),(un,u),(gn,g) in itertools.product(R.items(),U.items(),{'before':1,'after':0}.items()):
        for early in ('usize(0)','i'):
            x=f'if (c) {{ break {early}; }} else {{ unit }};'; a=(NZ+x) if g else (x+NZ)
            yield f'break/{rn}/{un}/{gn}/{early}',f'let k = loop (i = usize(0)) {{ {a} {r} if (i < usize(3)) {{ continue(usize(0)); }} else {{ break r; }} }}; {u}'
            yield f'last/{rn}/{un}/{gn}/{early}',f'let k = loop (i = usize(0)) {{ {a} {r} break r; }}; {u}'
            y=f'if (c) {{ if (i < usize(3)) {{ continue(i + usize(1), usize(0)); }} else {{ break p; }} }} else {{ unit }};'; a2=(NZ+y) if g else (y+NZ)
            yield f'continue/{rn}/{un}/{gn}/{early}',f'let k = loop (i = usize(0), p = usize(0)) {{ {a2} {r} if (i < usize(3)) {{ continue(i + usize(1), r); }} else {{ break p; }} }}; {u}'
            yield f'arm/{rn}/{un}/{gn}/{early}',f'let k = loop (i = usize(0)) {{ {NZ if g else ""} let w = if (c) {{ {early} }} else {{ {NZ} {r} r }}; break w; }}; {u}'
            yield f'armret/{rn}/{un}/{gn}/{early}',f'let k = loop (i = usize(0)) {{ {NZ if g else ""} let w = if (c) {{ {early} }} else {{ {NZB} {r} if (n == usize(1)) {{ break r; }} else {{ unit }}; r }}; if (i < usize(2)) {{ continue(usize(0)); }} else {{ break w; }} }}; {u}'
            yield f'if/{rn}/{un}/{gn}/{early}',f'{NZ if g else ""} let i = usize(0); let k = if (c) {{ {early} }} else {{ {NZ} {r} r }}; {u}'
            yield f'three/{rn}/{un}/{gn}/{early}',f'{NZ if g else ""} let i = usize(0); let k = if (c) {{ {early} }} else {{ if (n < usize(2)) {{ i }} else {{ {NZ} {r} r }} }}; {u}'
            yield f'inner/{rn}/{un}/{gn}/{early}',f'{NZ if g else ""} let i = usize(0); let k = if (c) {{ {early} }} else {{ {NZ} loop (j = usize(0)) {{ {r} if (j < usize(2)) {{ continue(j + usize(1)); }} else {{ break r; }} }} }}; {u}'
if __name__=='__main__':
    X=[(n,loops.text(b),verdict(loops.text(b),loops.IN)[0]) for n,b in dict(forms()).items()]
    print(len(X),'ok',sum(v is None for *_,v in X),'bad',sum(v is not None for *_,v in X))
    for K in sys.argv[1:]:
        r=[loops.chk(K,t) for _,t,_ in X]; f=[n for (n,_,v),q in zip(X,r) if v and q=='OK']
        print(os.path.basename(K),'bad accepted',len(f),f[:4],'| good accepted',sum(v is None and q=='OK' for (*_,v),q in zip(X,r)),collections.Counter(q for (*_,v),q in zip(X,r) if v is None and q!='OK').most_common(4))
