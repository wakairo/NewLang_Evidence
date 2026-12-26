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

S['grab']='''fn grab(fd: i32, tries: usize) -> Got {
    loop (i = usize(0)) {
        if (i < tries) {
            match try_heap_array<u8>(usize(4)) {
                None => { return Got::Gone; },
                Some(h) => {
                    let n = loan_write(h) { |r| c_read(fd, array_span(r)) };
                    if (n < i64(0)) { release_heap(h); return Got::Gone; } else { unit };
                    let k = usize(n);
                    if (k > usize(4)) { release_heap(h); unit } else {
                        if (k == usize(0)) { release_heap(h); unit } else { return Got::Ok(Buf { data: h, used: k }); }
                    };
                },
            };
            continue(i + usize(1));
        } else { break Got::Gone; }
    }
}
EXP {
    match grab(fd, len(o)) {
        Gone => { i64(-1) },
        Full(b) => { let Buf { data, used } = b; release_heap(data); i64(-2) },
        Ok(b) => { let Buf { data, used } = b;
            let v = loan_read(data) { |r| let p = array_span(r); if (used <= len(p)) { c_write(fd, subspan(p, usize(0), used)) } else { i64(9) } };
            release_heap(data); v },
    }
}
'''
S['outer']='''fn seek(h: HeapArray<u8>, s: span<read,u8>, t: u8) -> Got {
    loop (i = usize(0)) {
        if (i < len(s)) {
            let c = read(element(s, i));
            if (c == t) { return Got::Ok(Buf { data: h, used: i }); } else { unit };
            if (c == u8(5)) { release_heap(h); return Got::Gone; } else { unit };
            continue(i + usize(1));
        } else { break Got::Full(Buf { data: h, used: len(s) }); }
    }
}
fn find(s: span<read,u8>, t: u8) -> Option<usize> {
    loop (i = usize(0)) {
        if (i < len(s)) {
            if (read(element(s, i)) == t) { return Option<usize>::Some(i); } else { unit };
            continue(i + usize(1));
        } else { return Option<usize>::None; }
    }
}
EXP {
    let e = match find(s, u8(3)) { None => { i64(0) }, Some(k) => { if (k < len(s)) { i64(read(element(s, k))) } else { i64(7) } }, };
    let g = match find(o, u8(2)) { None => { i64(0) }, Some(k) => { if (k < len(o)) { store(element(o, k), u8(1)); i64(2) } else { i64(7) } }, };
    match try_heap_array<u8>(usize(5)) { None => { e }, Some(h) => {
        match seek(h, s, u8(4)) {
            Gone => { g },
            Full(b) => { let Buf { data, used } = b; release_heap(data); i64(-2) },
            Ok(b) => { let Buf { data, used } = b;
                let v = loan_read(data) { |r| let p = array_span(r); if (used < len(p)) { i64(read(element(p, used))) } else { i64(1) } };
                release_heap(data); v },
        }
    }, }
}
'''
S['fillret']='''fn fillz(h: HeapArray<u8>, s: span<read,u8>, fd: i32) -> Option<HeapArray<u8>> {
    let cap = loan_read(h) { |r| len(array_span(r)) };
    loop (i = usize(0)) {
        if (i < cap) {
            if (i < len(s)) {
                let c = read(element(s, i));
                if (c == u8(0)) { return Option<HeapArray<u8>>::Some(h); } else { unit };
                if (c == u8(200)) { release_heap(h); return Option<HeapArray<u8>>::None; } else { unit };
                loan_write(h) { |r| store(element(array_span(r), i), c); };
            } else { unit };
            continue(i + usize(1));
        } else { break Option<HeapArray<u8>>::Some(h); }
    }
}
EXP {
    match try_heap_array<u8>(usize(3)) { None => { i64(0) }, Some(h) => {
        match fillz(h, s, fd) { None => { i64(1) }, Some(g) => {
            let x = loan_read(g) { |r| { let p = array_span(r); if (usize(2) < len(p)) { usize(read(element(p, usize(2)))) } else { usize(0) } } };
            let y = loan_read(g) { |r| let p = array_span(r); if (x < len(p)) { read(element(p, x)) } else { u8(0) } };
            release_heap(g); i64(y) }, }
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
