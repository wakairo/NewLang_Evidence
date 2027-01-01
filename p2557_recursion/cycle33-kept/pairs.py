import subprocess,sys,itertools,re
from concurrent.futures import ThreadPoolExecutor
N=sys.argv[1]
def prog(k,bad,form,way,src,ty):
    n=k+1; good=('p','q') if src=='param' else (f'{ty}(2)',f'{ty}(5)')
    vals=[good]*(n-1)+[good[::-1] if bad else good]
    decl=''; D='let d = HI - LO;'
    if form=='struct': decl='struct R { lo: T, hi: T }\n'; X='R'; mk=lambda v:f'R {{ lo: {v[0]}, hi: {v[1]} }}'; use=lambda c:D.replace('HI',c+'@hi').replace('LO',c+'@lo')
    if form=='nest': decl='struct Q { lo: T, hi: T }\nstruct R { q: Q, k: u8 }\n'; X='R'; mk=lambda v:f'R {{ q: Q {{ lo: {v[0]}, hi: {v[1]} }}, k: u8(1) }}'; use=lambda c:D.replace('HI',c+'@q@hi').replace('LO',c+'@q@lo')
    if form=='sum': decl='struct Q { lo: T, hi: T }\nsum R { Nil, Full(Q), }\n'; X='R'; mk=lambda v:f'R::Full(Q {{ lo: {v[0]}, hi: {v[1]} }})'; use=lambda c:f'let d = match {c} {{ Nil => {{ T(0) }}, Full(z) => {{ z@hi - z@lo }}, }};'
    if form=='array': X='Array<T, 2>'; mk=lambda v:f'Array<T, 2>{{{v[0]}, {v[1]}}}'; use=lambda c:f'let lo = loan_read({c}) {{ |r| read(element(array_span(r), usize(0))) }}; let hi = loan_read({c}) {{ |r| read(element(array_span(r), usize(1))) }}; let d = hi - lo;'
    if form=='flat':
        names=[(f'l{i}',f'h{i}') for i in range(n)]
    else: names=[f'x{i}' for i in range(n)]
    g='if (p <= q) { unit } else { return usize(0); };' if src=='param' else ''
    if form=='flat':
        mk2=lambda v:v
        use=lambda c:D.replace('HI',c[1]).replace('LO',c[0])
        fl=[a for p in names for a in p]; fv=[a for p in vals for a in p]; fn=[a for p in names[1:]+names[-1:] for a in p]
    else: fl=names; fv=[mk(v) for v in vals]; fn=names[1:]+names[-1:]
    if way=='carry':
        lp='loop ('+', '.join(f'{a} = {b}' for a,b in zip(fl,fv))+f', i = usize(0)) {{ if (i >= usize(9)) {{ break usize(0); }} else {{ unit }}; {use(names[0])} continue('+', '.join(fn)+', i + usize(1)); }'
    elif way in('place','refs'):
        pre=''.join(f'let {a} = {b}; ' for a,b in zip(fl,fv))
        st=''.join(f'let t{i} = {b}; loan_write({a}) {{ |w| store(w, t{i}) }}; ' for i,(a,b) in enumerate(zip(fl,fn)))
        lp=pre+f'loop (i = usize(0)) {{ if (i >= usize(9)) {{ break usize(0); }} else {{ unit }}; {use(names[0])} {st} continue(i + usize(1)); }}'
    return re.sub(r'\bT\b',ty,decl+f'fn main() -> unit {{ unit }}\nexport(c) fn go(p: T, q: T) -> usize {{ {g}\n{lp} }}\n')
def one(j):
    f='/tmp/sp/%s.nl'%'-'.join(map(str,j)); open(f,'w').write(prog(*j))
    r=subprocess.run([N,'--check',f],capture_output=True,text=True)
    return j,(r.returncode,(r.stderr+r.stdout).split('[')[1].split(']')[0] if r.returncode else 'ok')
if __name__=='__main__':
  js=list(itertools.product((1,2,3,5,8),(0,1),('flat','struct','nest','sum','array'),('carry','place'),('const','param'),('usize','u8')))
  with ThreadPoolExecutor(4) as x:
    for j,r in x.map(one,js): print(*j,*r)
