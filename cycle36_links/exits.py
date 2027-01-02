import subprocess,sys,itertools,collections
from concurrent.futures import ThreadPoolExecutor
L='Option<ptr<Node>>'; S='struct Node { a: usize, b: usize, next: Option<ptr<Node>> }\n'
W=f'{{ let w5 = ref_from_ptr(write, hq, d); store(w5@next, {L}::Some(hp)) }}; '
RD='{ let y5 = ref_from_ptr(read, hq, d); let y6 = read(y5@b); unit }; '
def shapes(R):  # R: the return statement text
    for w,wn in ((W,'write'),(RD+W,'read, write')):
        yield 'return first/'+wn,f'if (c) {{ return {R}; }} else {{ unit }}; {w}'
        yield 'return in else/'+wn,f'if (c) {{ unit }} else {{ return {R}; }}; {w}'
        yield 'write, return/'+wn,f'if (c) {{ {w}return {R}; }} else {{ unit }}; '
        yield 'both return/'+wn,f'if (c) {{ return {R}; }} else {{ {w}return {R}; }}; '
        yield 'two returns/'+wn,f'if (c) {{ return {R}; }} else {{ unit }}; if (e) {{ {w}return {R}; }} else {{ unit }}; '
        yield 'nested/'+wn,f'if (c) {{ if (e) {{ return {R}; }} else {{ unit }}; unit }} else {{ unit }}; {w}'
        yield 'arm/'+wn,f'if (c) {{ unit }} else {{ {w}unit }}; '
        yield 'match return/'+wn,f'match o {{ None => {{ return {R}; }}, Some(k) => {{ unit }}, }}; {w}'
        yield 'match arm/'+wn,f'match o {{ None => {{ unit }}, Some(k) => {{ {w}unit }}, }}; '
        yield 'break first/'+wn,f'loop (i = usize(0)) {{ if (c) {{ break unit; }} else {{ unit }}; {w}break unit; }}; '
        yield 'break after/'+wn,f'loop (i = usize(0)) {{ if (c) {{ {w}break unit; }} else {{ unit }}; break unit; }}; '
        yield 'rounds/'+wn,f'loop (i = usize(0)) {{ if (i < n) {{ {w}continue(i + usize(1)); }} else {{ break unit; }} }}; '
        yield 'return in a loop/'+wn,f'loop (i = usize(0)) {{ if (c) {{ return {R}; }} else {{ unit }}; {w}break unit; }}; '
        yield 'return in rounds/'+wn,f'loop (i = usize(0)) {{ if (i < n) {{ if (c) {{ return {R}; }} else {{ unit }}; {w}continue(i + usize(1)); }} else {{ break unit; }} }}; '
        yield 'loan/'+wn,f'let z0 = u8(1); loan_read(z0) {{ |zz| if (c) {{ unit }} else {{ {w}unit }} }}; '
        yield 'loan break/'+wn,f'loop (i = usize(0)) {{ let z0 = u8(1); loan_read(z0) {{ |zz| if (c) {{ unit }} else {{ {w}unit }} }}; if (e) {{ break unit; }} else {{ unit }}; {w}break unit; }}; '
P='hp: ptr<Node>, hq: ptr<Node>, c: bool, e: bool, o: Option<u8>, n: usize, d: ref<read,LifetimeDomain>'; A='hp, hq, c, e, o, n, d'
ZERO='(%s - %s)'
def prog():
  for kind,R,T in (('unit','unit','unit'),('link',f'{L}::None',L),('number','usize(1)','usize')):
    for name,b in shapes(R):
      h=f'fn h({P}) -> {T} {{ {b}{R} }}\n'
      calls={'call':(h,f'let g = h({A}); '),'two calls':(h+f'fn h2({P}) -> {T} {{ h({A}) }}\n',f'let g = h2({A}); '),
       'in an arm':(h,f'if (e) {{ let g = h({A}); unit }} else {{ unit }}; '),'in a loop':(h,f'loop (i9 = usize(0)) {{ if (i9 < n) {{ let g = h({A}); continue(i9 + usize(1)); }} else {{ break unit; }} }}; ')}
      if R=='unit' and 'return' not in name: calls['in place']=('',b)
      for cn,(hh,cs) in calls.items():
        for pre in ('','let y0 = { let y1 = ref_from_ptr(read, hq, d); read(y1@b) }; '):
          for q in ('same','kept'):
            # same: claims that hq.next is hp. kept: claims that hq.next is what it was
            use=f'let l7 = {{ let r6 = ref_from_ptr(read, hq, d); read(r6@next) }}; '
            z=f'let z9 = {{ let r0 = ref_from_ptr(read, {"hp" if q=="same" else "t9"}, d); read(r0@b) }}; '
            if q=='same': f=f'fn f({P}) -> usize {{ {pre}{cs}{use}match l7 {{ None => {{ usize(0) }}, Some(t8) => {{ {z}let r = ref_from_ptr(read, t8, d); if (read(r@b) == z9) {{ usize(0) }} else {{ usize(0) - usize(1) }} }}, }} }}\n'
            else: f=f'fn f({P}) -> usize {{ {pre}let l9 = {{ let r6 = ref_from_ptr(read, hq, d); read(r6@next) }}; match l9 {{ None => {{ usize(0) }}, Some(t9) => {{ {z}{cs}{use}match l7 {{ None => {{ usize(0) - usize(1) }}, Some(t8) => {{ let r = ref_from_ptr(read, t8, d); if (read(r@b) == z9) {{ usize(0) }} else {{ usize(0) - usize(1) }} }}, }} }}, }} }}\n'
            yield f'{kind}/{name}/{cn}/{"first" if pre else "-"}/{q}',S+hh+f
if __name__=='__main__':
    K=sys.argv[1:]; X=list(prog())
    def one(x): return x[0],x[1],[(lambda r:(r.returncode,'UNENTERED' in r.stderr, r.stderr[:140]))(subprocess.run([k,'--check','/dev/stdin'],input=x[1],capture_output=True,text=True)) for k in K]
    R=list(ThreadPoolExecutor(4).map(one,X)); print(len(R))
    for i,k in enumerate(K):
        a=[r for r in R if r[2][i][0]==0]; print(k,collections.Counter(r[2][i][0] for r in R),'WRONG',len(a),[r[0] for r in a][:12])
    c=collections.Counter(); 
    for r in R:
        import re; m=re.search(r'\[([A-Z0-9-]+)\]',r[2][0][2]); c[m and m[1]]+=1
    print(c)
