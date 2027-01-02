"""linkを置く関数の呼出しを並べ、受理の上限の本数、メモリが100MBを超える最初の本数、その時の（秒、KB）を出す。usage: manylink36.py newlangc…"""
import os,subprocess,sys,tempfile
K=sys.argv[1:]; f=tempfile.mktemp(suffix=".nl")
def t(k,f):
    p=subprocess.Popen([k,"--check",f],stdout=-3,stderr=-3); _,s,u=os.wait4(p.pid,0); p.returncode=0; return u.ru_utime+u.ru_stime,u.ru_maxrss,s
O='Option<ptr<N>>'
H=f'struct N {{ k: u8, next: {O} }}\nfn ln(p: ptr<N>, a: ptr<N>, b: ptr<N>, c: bool, s: ref<read,LifetimeDomain>) -> unit {{ let w = ref_from_ptr(write, p, s); if (c) {{ store(w@next, {O}::Some(a)) }} else {{ store(w@next, {O}::Some(b)) }} }}\n'
def mk(body,n):
    V=['n%d'%i for i in range(n)]; end=lambda v:f'let {v}e = loan_exclusive_read(d) {{ |w| destroy({v}, w) }}; deallocate({v}a, erase_slot<N>({v}e)); '
    s=body+''.join(end(v) for v in reversed(V))+'finalize_domain(d); unit'
    for i in range(n-1,-1,-1):
        v=V[i]; s='match try_allocate_one<N>() { None => { '+''.join(end(w) for w in reversed(V[:i]))+f'finalize_domain(d); unit }}, Some(g{v}) => {{ let OneBacking {{ allocation: {v}a, raw: {v}w }} = g{v}; let {v}s = into_slot<N>({v}w); let {v} = loan_read(d) {{ |j| initialize({v}s, N {{ k: u8(1), next: {O}::None }}, j) }}; {s} }}, }}'
    return H+f'fn go(c: bool) -> unit {{ let d = lifetime_domain(); {s} }}\nfn main() -> unit {{ unit }}\n'
b1=lambda i,n:f'loan_read(d) {{ |s| ln(n{i%n}, n{(i+1)%n}, n{(i*3+2)%n}, c, s) }}; '
b2=lambda i,n:f'loan_read(d) {{ |s| let r = ref_from_ptr(read, n{i%n}, s); let l = read(r@next); ln(n{i%n}, n{(i+1)%n}, n{(i*3+2)%n}, c, s) }}; '
for lab,bd,n in (('置く',b1,8),('読んで置く',b2,8),('置く',b1,4)):
  for k in K:
    lo,hi=1,600; cl=None
    def ok(m):
        global q
        open(f,'w').write(mk(''.join(bd(i,n) for i in range(m)),n)); return t(k,f)
    while hi-lo>1:
        mid=(lo+hi)//2
        if ok(mid)[2]==0: lo=mid
        else: hi=mid
    a,b=1,lo
    while b-a>1:
        mid=(a+b)//2
        if ok(mid)[1]<100000 : a=mid
        else: b=mid
    ok(hi); e=subprocess.run([k,'--check',f],capture_output=True,text=True).stderr[:130]
    print(lab,n,k,'受理の上限',lo,'重くなる所',b,ok(b)[:2],e.strip(),flush=True)
os.remove(f)
