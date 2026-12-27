import re,random,subprocess,sys,os,time,collections
from concurrent.futures import ThreadPoolExecutor
N=sys.argv[1]; seed=int(sys.argv[2]); secs=float(sys.argv[3]); W=sys.argv[4]; os.makedirs(W,exist_ok=True)
rnd=random.Random(seed)
D='''extern(c) type Log;
unchecked extern(c) fn c_read(fd: i32, to: span<write,u8>) -> i64;
unchecked extern(c) fn c_write(fd: i32, from: span<read,u8>) -> i64;
unchecked extern(c) fn log_put(l: ref<write,Log>, t: span<read,u8>) -> i32;
unchecked extern(c) fn pick(n: usize) -> usize;
unchecked extern(c) fn mix(a: span<write,u8>, b: span<read,u8>) -> unit;
struct Buf { data: HeapArray<u8>, used: usize }
sum Got { Ok(Buf), Full(Buf), Gone, }
'''
H='fn go(nonnull l: ref<write,Log>, nonnull s: span<read,u8>, nonnull o: span<write,u8>, fd: i32) -> i64'
S={}

D+='''struct Hdr { at: usize, n: usize, tag: Pair }
struct Pair { x: u8, y: u8 }
fn zero() -> Hdr { Hdr { at: usize(0), n: usize(0), tag: Pair { x: u8(0), y: u8(0) } } }
fn sum2(s: span<read,u8>, at: usize, n: usize) -> i64 { if (at <= len(s)) { if (n <= { len(s) - at }) { log_len(subspan(s, at, n)) } else { i64(-1) } } else { i64(-1) } }
fn log_len(s: span<read,u8>) -> i64 { if (usize(0) < len(s)) { i64(read(element(s, usize(0)))) } else { i64(0) } }
'''
S['hdrs']='''fn open(h: ref<write,Hdr>, i: usize, c: u8) -> unit { store(h@at, i); store(h@n, usize(0)); store(h@tag, Pair { x: c, y: u8(1) }) }
fn more(h: ref<write,Hdr>) -> bool { let n = read(h@n); if (n < usize(9)) { store(h@n, n + usize(1)); true } else { false } }
fn parse(s: span<read,u8>, t: span<write,Hdr>, k: ref<write,usize>) -> bool {
    loop (i = usize(0)) {
        if (i < len(s)) {
            let c = read(element(s, i));
            let u = read(k);
            if (c == u8(1)) {
                if (u < len(t)) { open(element(t, u), i, c); store(k, u + usize(1)); unit } else { return false; }
            } else {
                if (usize(0) < u) { let j = u - usize(1); if (j < len(t)) { let ok = more(element(t, j)); unit } else { return false; } } else { unit }
            };
            continue(i + usize(1));
        } else { return true; }
    }
}
EXP {
    match try_heap_array<Hdr>(usize(2)) { None => { i64(0) }, Some(h) => {
        let k = usize(0);
        loan_write(h) { |w| let t = array_span(w); if (usize(1) < len(t)) { store(element(t, usize(0)), zero()); store(element(t, usize(1)), zero()) } else { unit } };
        let ok = loan_write(h) { |w| loan_write(k) { |q| parse(s, array_span(w), q) } };
        let v = loan_read(h) { |r| let t = array_span(r); let u = k; if (u < len(t)) { let e = element(t, u); let a = read(e@at); let n = read(e@n); sum2(s, a, n) } else { i64(3) } };
        release_heap(h); v }, }
}
'''
S['index']='''fn step(e: ref<write,Hdr>, m: usize) -> usize { let n = read(e@n); if (n < m) { store(e@n, n + usize(1)); n } else { store(e@n, usize(0)); usize(0) } }
fn exch(a: ref<write,Hdr>, b: ref<write,Hdr>) -> unit { let x = read(a); store(a, read(b)); store(b, x) }
EXP {
    let a = Array<Hdr,3>{zero(), zero(), zero()};
    let i = if (len(s) < usize(3)) { len(s) } else { usize(2) };
    loan_write(a) { |w| let t = array_span(w); if (i < len(t)) { let e = element(t, i); store(e@at, i); let q = step(e, usize(3)); exch(element(t, i), element(t, usize(0))); unit } else { unit } };
    let j = loan_read(a) { |r| let t = array_span(r); if (usize(0) < len(t)) { { let z = element(t, usize(0)); read(z@at) } } else { usize(0) } };
    if (j < len(s)) { let c = read(element(s, j)); if (j < len(o)) { store(element(o, j), c); i64(1) } else { i64(2) } } else { i64(0) }
}
'''
S['put']='''struct Cur { pos: usize, left: usize }
fn grab1(q: ref<write,Cur>, s: span<read,u8>) -> Option<u8> {
    let p = read(q@pos); let n = read(q@left);
    if (p < len(s) && usize(0) < n) { store(q@pos, p + usize(1)); store(q@left, n - usize(1)); Option<u8>::Some(read(element(s, p))) } else { store(q@left, usize(0)); Option<u8>::None }
}
fn hop(q: ref<write,Cur>, s: span<read,u8>, m: usize) -> bool {
    let p = read(q@pos);
    if (p <= len(s)) { if (m <= { len(s) - p }) { store(q@pos, p + m); return true; } else { store(q@pos, len(s)); unit } } else { return false; };
    false
}
EXP {
    let c = Cur { pos: usize(0), left: usize(3) };
    let a = loan_write(c) { |q| grab1(q, s) };
    let x = match a { None => { u8(0) }, Some(v) => { v }, };
    let g = loan_write(c) { |q| hop(q, s, usize(x)) };
    let Cur { pos, left } = c;
    if (g) { if (pos < len(s)) { let y = read(element(s, pos)); if (left < len(o)) { store(element(o, left), y); i64(1) } else { i64(2) } } else { i64(3) } } else { i64(4) }
}
'''
def mut(s):
    i=s.index('\n',s.index('{')) if False else 0
    for _ in range(rnd.choice((1,1,1,2,2,3))):
        L=s.split('\n'); c=rnd.random()
        if c<.35:
            T=[m for m in re.finditer(r'release_heap\(\w+\);|return [^;]*;|store\([^;]*\);|c_read\([^;{}]*\);|mix\([^;]*\);',s)]
            if not T: continue
            m=rnd.choice(T); t=m[0]
            r=rnd.choice(['',t+' '+t]) ; s=s[:m.start()]+r+s[m.end():]
        elif c<.6:
            T=[m for m in re.finditer(r'<=|>=|==|(?<= )[<>](?= )|usize\(\d+\)',s)]; m=rnd.choice(T);t=m[0]
            r=f'usize({max(0,int(t[6:-1])+rnd.choice((-1,1,2)))})' if t[0]=='u' else rnd.choice([x for x in('<','<=','>','>=','==') if x!=t]); s=s[:m.start()]+r+s[m.end():]
        elif c<.85:
            T=[m for m in re.finditer(r'\b(at|n|h|k|a|b|c|e|u|p|j|i|q|x|v|g|m|left|pos|s|o|y|t)\b(?!\()(?!:)',s)]; m=rnd.choice(T)
            s=s[:m.start()]+rnd.choice(T)[0]+s[m.end():]
        else:
            T=[m for m in re.finditer(r'Got::(Ok|Full|Gone)(\([^;]*?\}\))?|Option<HeapArray<u8>>::(None|Some\(h\))|loan_(read|write)',s)]
            if not T: continue
            a,b=rnd.choice(T),rnd.choice(T); s=s[:a.start()]+b[0]+s[a.end():]
    return s
M='''#include "%s.h"
#include "ff.h"
#include <stdlib.h>
#include <string.h>
#include <stdio.h>
#include <signal.h>
#include <unistd.h>
static unsigned long long x=%dull; static size_t r(void){x^=x<<13;x^=x>>7;x^=x<<17;return x>>5;}
static int fa=-1,ac; void*__real_malloc(size_t); void*__wrap_malloc(size_t n){ if(fa>=0&&ac++==fa) return 0; return __real_malloc(n);} 
void*__real_calloc(size_t,size_t); void*__wrap_calloc(size_t a,size_t n){ if(fa>=0&&ac++==fa) return 0; return __real_calloc(a,n);} 
void*__real_aligned_alloc(size_t,size_t); void*__wrap_aligned_alloc(size_t a,size_t n){ if(fa>=0&&ac++==fa) return 0; return __real_aligned_alloc(a,n);} 
static uint8_t V(void){static const uint8_t v[]={0,1,2,3,4,5,200,255};return v[r()%%8];}
static volatile uint8_t sink;
int64_t c_read(int32_t fd,uint8_t*t,size_t n){(void)fd;for(size_t i=0;i<n;i++){sink=t[i];t[i]=V();}size_t k=r()%%8;return k==0?-1:k==1?0:k==2?(int64_t)n+1:k==3?INT64_MAX:(int64_t)(r()%%(n+1));}
int64_t c_write(int32_t fd,const uint8_t*t,size_t n){(void)fd;for(size_t i=0;i<n;i++)sink=t[i];size_t k=r()%%8;return k==0?-1:k==1?(int64_t)n+1:(int64_t)(r()%%(n+1));}
int32_t log_put(Log*l,const uint8_t*t,size_t n){for(size_t i=0;i<n;i++)sink=t[i];l->n+=n;return (int32_t)(r()%%5)-2;}
size_t pick(size_t n){size_t k=r()%%8;return k==0?SIZE_MAX:r()%%(n+2);}
void mix(uint8_t*a,size_t an,const uint8_t*b,size_t bn){if(an&&bn&&(uintptr_t)a<(uintptr_t)b+bn&&(uintptr_t)b<(uintptr_t)a+an){fprintf(stderr,"OVERLAP-REACHED\\n");_exit(77);}for(size_t i=0;i<bn;i++)sink=b[i];for(size_t i=0;i<an;i++)a[i]=V();}
int main(void){alarm(5);for(int it=0;it<3000;it++){Log l={0};size_t sn=r()%%5,on=r()%%6;uint8_t*s=__real_malloc(sn+!sn),*o=__real_malloc(on+!on);for(size_t i=0;i<sn;i++)s[i]=V();for(size_t i=0;i<on;i++)o[i]=V();
 fa=(int)(r()%%6)-2;ac=0; go(&l,sn?s:s+1,sn,on?o:o+1,on,3); fa=-1; free(s);free(o);}return 0;}
'''
def one(a):
    i,name,s=a; b=f'{W}/m{i}'; t=D+s.replace('EXP','export(c) '+H)
    open(b+'.nl','w').write(t)
    try: q=subprocess.run([N,'--emit-c-library',b,b+'.nl','--c-header','ff.h'],capture_output=True,text=True,timeout=30)
    except subprocess.TimeoutExpired: return 'slow',name,''
    m=re.search(r'\[([A-Z0-9-]+)\]',q.stderr)
    if q.returncode:
        os.remove(b+'.nl'); return ('refused',name,m[1] if m else q.stderr[:200])
    open(b+'_m.c','w').write(M%(os.path.basename(b),88172645463325252+i))
    g=subprocess.run(['gcc-14','-std=gnu17','-w','-O1','-g','-I.','-I'+W,'-fsanitize=address,undefined','-fno-sanitize-recover=all','-Wl,--wrap=malloc,--wrap=calloc,--wrap=aligned_alloc',b+'.c',b+'_extern.c',b+'_m.c','-o',b],capture_output=True,text=True)
    if g.returncode: return 'GCC',name,g.stderr[:400]
    p=subprocess.run([b],capture_output=True,text=True,errors='replace',env={'ASAN_OPTIONS':'detect_leaks=1'})
    os.remove(b)
    e=p.stderr
    if 'Sanitizer' in e or 'runtime error' in e or 'OVERLAP-REACHED' in e or p.returncode==77: return 'BAD',name,f'{b}.nl '+' '.join(re.findall(r'(?:ERROR|SUMMARY): .*|runtime error.*|OVERLAP.*',e)[:2])
    return ('ok' if p.returncode==0 else 'hang' if p.returncode==-14 else 'trap: '+re.sub(r'm\d+','m',e.strip()[:70])),name,''
C=collections.Counter();RC=collections.Counter()
base=[(k,n,s) for k,(n,s) in enumerate(S.items())]
with ThreadPoolExecutor(4) as ex:
    for r_ in ex.map(one,base): print('BASE',r_)
    t0=time.time();i=10;seen=set()
    while time.time()-t0<secs:
        A=[]
        while len(A)<200:
            n=rnd.choice(list(S)); s=mut(S[n])
            if s in seen or s==S[n]: continue
            seen.add(s); A.append((i,n,s)); i+=1
        for r_ in ex.map(one,A):
            C[r_[0]]+=1
            if r_[0]=='refused': RC[r_[2]]+=1
            if r_[0] in('BAD','GCC'): print(r_)
print(dict(C)); print(RC.most_common(14))
