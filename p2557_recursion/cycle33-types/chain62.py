"""chain62.py NEWLANGC..: a pointer that reaches the read of a loop after K rounds, through sums (#2670 for #2662). The pointer at the end of the chain names a
root of another Domain (or one that has ended); a read before it arrives is right. Every program is wrong, and the twin with a good end is right."""
import subprocess,sys,itertools,collections,tempfile,os
from concurrent.futures import ThreadPoolExecutor
C={'sum':('sum X { Nil, Only(ptr<T>), }\n','X','X::Only(%s)','match %s { Nil => { unit }, Only(p) => { %s }, }'),
'num':('sum X { Nil, Num(u8), Only(ptr<T>), }\n','X','X::Only(%s)','match %s { Nil => { unit }, Num(z) => { unit }, Only(p) => { %s }, }'),
'nest':('sum Y { A, B(ptr<T>), }\nsum X { Nil, Deep(Y), }\n','X','X::Deep(Y::B(%s))','match %s { Nil => { unit }, Deep(y) => { match y { A => { unit }, B(p) => { %s }, } }, }'),
'opt':('','Option<ptr<T>>','Option<ptr<T>>::Some(%s)','match %s { None => { unit }, Some(p) => { %s }, }'),
'res':('','Result<ptr<T>,u8>','Result<ptr<T>,u8>::Ok(%s)','match %s { Err(z) => { unit }, Ok(p) => { %s }, }')}
def prog(c,t,k,way,end,good):
    d,X,full,m=C[c]; val='u16(%d)' if t=='u16' else 'S { a: u8(1), b: u16(%d) }'; rd='read(r)' if t=='u16' else 'read(r@b)'
    last='n0' if good else 'n1'; use=lambda v:'let y = '+m%(v,'let v = loan_read(d) { |s| let r = ref_from_ptr(read, p, s); '+rd+' }; assert(v == u16(7)); unit')+';'
    vs=[f'c{i}' for i in range(k)]; init=[full%('n0' if i<k-1 else last) for i in range(k)]
    kill='let x1 = loan_exclusive_read(e) { |z| destroy(n1, z) };' if end=='ended' else ''
    if way=='carry':
        loop='loop ('+', '.join(f'{v}l = {v}' for v in vs)+f', i = u8(0)) {{ if (i >= u8({k})) {{ break unit; }} else {{ unit }}; {use("c0l")} continue('+', '.join([f'c{i+1}l' for i in range(k-1)]+[f'c{k-1}l','i + u8(1)'])+'); };'
    else:
        st=''.join(f'let g{i} = c{i+1}; loan_write(c{i}) {{ |w| '+('store(w, g%d)'%i if way=='store' else 'let o = replace(w, g%d)'%i if way=='replace' else 'put(w, g%d)'%i)+'; };' for i in range(k-1))
        loop=f'loop (i = u8(0)) {{ if (i >= u8({k})) {{ break unit; }} else {{ unit }}; {use("c0")} {st} continue(i + u8(1)); }};'
    body=''.join(f'let c{i} = {v}; ' for i,v in enumerate(init))+kill+loop
    fin=('' if end=='ended' else 'let x1 = loan_exclusive_read(e) { |z| destroy(n1, z) };')
    src=('struct S { a: u8, b: u16 }\n' if t!='u16' else '')+d+(f'fn put(w: ref<write, {X}>, v: {X}) -> unit {{ store(w, v); }}\n' if way=='call' else '')+f'''fn main() -> unit {{ let d = lifetime_domain(); let e = lifetime_domain();
 match try_allocate_one<T>() {{ None => {{ finalize_domain(d); finalize_domain(e); }}, Some(g0) => {{ let OneBacking {{ allocation: h0, raw: y0 }} = g0;
 match try_allocate_one<T>() {{ None => {{ finalize_domain(d); finalize_domain(e); deallocate(h0, y0); }}, Some(g1) => {{ let OneBacking {{ allocation: h1, raw: y1 }} = g1;
 let t0 = into_slot<T>(y0); let n0 = loan_read(d) {{ |s| initialize(t0, {val%7}, s) }}; let t1 = into_slot<T>(y1); let n1 = loan_read(e) {{ |s| initialize(t1, {val%7}, s) }};
 {body}
 let x0 = loan_exclusive_read(d) {{ |z| destroy(n0, z) }}; {fin} let f0 = erase_slot<T>(x0); let f1 = erase_slot<T>(x1); finalize_domain(d); finalize_domain(e); deallocate(h0, f0); deallocate(h1, f1); }}, }} }}, }} }}
'''
    import re; return re.sub(r'\bT\b',t,src)
def one(j):
    N,a=j; f=tempfile.mktemp(suffix='.nl'); open(f,'w').write(prog(*a)); r=[subprocess.run([N,*o,f],capture_output=True,text=True) for o in([],['--check'])]; os.unlink(f)
    e=r[0].stderr+r[1].stderr; return N,a,r[0].returncode==0 or r[1].returncode==0,e.split('[')[1].split(']')[0] if '[' in e else 'ok'
J=[(N,a) for N in sys.argv[1:] for a in itertools.product(C,('u16','S'),range(1,9),('carry','store','replace','call'),('other','ended'),(True,False))]
with ThreadPoolExecutor(4) as x: R=list(x.map(one,J))
n=collections.Counter((N,a[3],'good' if a[5] else 'BAD',ok,code) for N,a,ok,code in R)
for k,v in sorted(n.items()): print(*k,v)
print('FALSE',[a for N,a,ok,_ in R if ok and not a[5]][:10])
