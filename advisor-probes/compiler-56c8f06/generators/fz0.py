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
S['push']='''fn push(b: Buf, c: u8) -> Got {
    let Buf { data, used } = b;
    let cap = loan_read(data) { |r| len(array_span(r)) };
    if (used < cap) {
        loan_write(data) { |r| store(element(array_span(r), used), c); };
        return Got::Ok(Buf { data: data, used: used + usize(1) });
    } else { unit };
    if (cap > usize(1000)) { return Got::Full(Buf { data: data, used: used }); } else { unit };
    let want = cap + usize(3);
    match try_heap_array<u8>(want) {
        None => { Got::Full(Buf { data: data, used: used }) },
        Some(n) => {
            loan_write(n) { |w| loan_read(data) { |r| copy_elements(subspan(array_span(w), usize(0), cap), array_span(r)); }; };
            loan_write(n) { |w| store(element(array_span(w), cap), c); };
            release_heap(data);
            Got::Ok(Buf { data: n, used: cap + usize(1) })
        },
    }
}
EXP {
    match try_heap_array<u8>(usize(1)) { None => { i64(0) }, Some(h) => {
        match push(Buf { data: h, used: usize(0) }, u8(1)) {
            Gone => { i64(5) },
            Full(b) => { let Buf { data, used } = b; release_heap(data); i64(99) },
            Ok(b) => { match push(b, u8(2)) {
                Gone => { i64(6) },
                Full(c) => { let Buf { data, used } = c; release_heap(data); i64(98) },
                Ok(c) => { let Buf { data, used } = c; let v = loan_read(data) { |r| log_put(l, array_span(r)) }; release_heap(data); i64(v) },
            } },
        }
    }, }
}
'''
S['recv']='''fn fill(h: HeapArray<u8>, fd: i32) -> Got {
    let n = loan_write(h) { |r| c_read(fd, array_span(r)) };
    if (n < i64(0)) { release_heap(h); return Got::Gone; } else { unit };
    let cap = loan_read(h) { |r| len(array_span(r)) };
    let k = usize(n);
    if (k > cap) { return Got::Full(Buf { data: h, used: cap }); } else { unit };
    if (k == usize(0)) { return Got::Full(Buf { data: h, used: usize(0) }); } else { unit };
    Got::Ok(Buf { data: h, used: k })
}
EXP {
    let m = pick(usize(9));
    if (m > usize(9)) { return i64(-7); } else { unit };
    match try_heap_array<u8>(m) { None => { i64(-1) }, Some(h) => {
        match fill(h, fd) {
            Gone => { i64(-2) },
            Full(b) => {
                let Buf { data, used } = b;
                match fill(data, fd) {
                    Gone => { i64(-3) },
                    Full(c) => { let Buf { data: e, used: u } = c; release_heap(e); i64(-4) },
                    Ok(c) => { let Buf { data: e, used: u } = c; release_heap(e); i64(4) },
                }
            },
            Ok(b) => {
                let Buf { data, used } = b;
                let cap = loan_read(data) { |r| len(array_span(r)) };
                let w = if (used <= cap) { loan_read(data) { |r| c_write(fd, subspan(array_span(r), usize(0), used)) } } else { i64(8) };
                release_heap(data);
                w
            },
        }
    }, }
}
'''
S['index']='''EXP {
    let t = Array<u8,4>{u8(1), u8(3), u8(0), u8(2)};
    let a = loan_write(t) { |r| let p = array_span(r);
        let k = usize(read(element(p, usize(0))));
        c_read(fd, subspan(p, usize(2), usize(2)));
        let j = usize(read(element(p, k)));
        mix(subspan(p, usize(0), usize(2)), subspan(p, usize(2), usize(2)));
        let q = usize(read(element(p, usize(1))));
        let z = if (q < usize(4)) { read(element(p, q)) } else { u8(0) };
        let y = read(element(p, j));
        i64(y) };
    let n = pick(len(o));
    if (n < len(o)) { store(element(o, n), u8(7)); c_read(fd, o); let v = usize(read(element(o, n))); if (v < len(o)) { mix(subspan(o, usize(0), v), subspan(s, usize(0), usize(0))); store(element(o, v), u8(1)); } else { unit } } else { unit };
    let w = log_put(l, s); if (w < i32(0)) { a } else { i64(w) }
}
'''
S['loops']='''fn all(fd: i32, s: span<read,u8>) -> i64 {
    loop (p = usize(0)) {
        if (p < len(s)) {
            let left = len(s) - p;
            let n = c_write(fd, subspan(s, p, left));
            if (n <= i64(0)) { break i64(-1); } else { unit };
            let k = usize(n);
            if (k > left) { break i64(-2); } else { unit };
            continue(p + k);
        } else { break i64(0); }
    }
}
fn keep(h: HeapArray<u8>, fd: i32) -> Option<HeapArray<u8>> {
    let ok = loop (i = i32(0)) {
        if (i < i32(3)) {
            let n = loan_write(h) { |r| c_read(fd, array_span(r)) };
            if (n > i64(0)) { break true; } else { unit };
            continue(i + i32(1));
        } else { break false; }
    };
    if (ok) { Option<HeapArray<u8>>::Some(h) } else { release_heap(h); Option<HeapArray<u8>>::None }
}
EXP {
    let e = all(fd, s);
    match try_heap_array<u8>(usize(4)) { None => { e }, Some(h) => {
        match keep(h, fd) { None => { i64(1) }, Some(g) => {
            let x = loan_read(g) { |r| { let p = array_span(r); if (usize(3) < len(p)) { usize(read(element(p, usize(3)))) } else { usize(0) } } };
            let y = loan_read(g) { |r| let p = array_span(r); if (x < len(p)) { read(element(p, x)) } else { u8(0) } };
            loan_write(g) { |r| let p = array_span(r); if (len(p) == usize(4)) { mix(subspan(p, usize(0), usize(2)), subspan(p, usize(2), usize(2))); } else { unit }; };
            let f = loan_read(g) { |r| all(fd, array_span(r)) };
            release_heap(g); f }, }
    }, }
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
            T=[m for m in re.finditer(r'\b(data|used|cap|n|h|k|b|c|e|u|p|j|q|x|v|g|m|left|s|o|want|fd)\b(?!\()(?!:)',s)]; m=rnd.choice(T)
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
