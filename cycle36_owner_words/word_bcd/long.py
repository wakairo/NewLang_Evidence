"""語Aの呼出しを並べた長い関数。usage: long.py BIN...   時間（秒）とメモリ（MB）"""
import subprocess,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
H='''struct N { k: u8, next: Option<ptr<N>> }
struct Own { r: ptr<N>, a: Allocation, d: LifetimeDomain, n: u8 }
fn close(o: Own) -> unit { let Own { r, a, d, n } = o; let e = loan_exclusive_read(d) { |w| destroy(r, w) }; deallocate(a, erase_slot<N>(e)); finalize_domain(d) }
fn pass(o: Own) -> Own { let Own { r, a, d, n } = o; loan_read(d) { |t| let w = ref_from_ptr(write, r, t); store(w@k, n) }; Own { r: r, a: a, d: d, n: n } }
fn echo(d: LifetimeDomain) -> LifetimeDomain { d }
fn own(g: OneBacking, v: u8) -> Own { let d = lifetime_domain(); let OneBacking { allocation, raw } = g; let s = into_slot<N>(raw); let p = loan_read(d) { |t| initialize(s, N { k: v, next: Option<ptr<N>>::None }, t) }; Own { r: p, a: allocation, d: d, n: v } }
fn again(o: Own) -> Own { let Own { r, a, d, n } = o; let e = loan_exclusive_read(d) { |w| destroy(r, w) }; let q = loan_read(d) { |t| initialize(e, N { k: u8(3), next: Option<ptr<N>>::None }, t) }; Own { r: q, a: a, d: d, n: n } }
fn fresh(o: Own) -> Own { let Own { r, a, d, n } = o; let e = loan_exclusive_read(d) { |w| destroy(r, w) }; finalize_domain(d); let c = lifetime_domain(); let q = loan_read(c) { |t| initialize(e, N { k: u8(3), next: Option<ptr<N>>::None }, t) }; Own { r: q, a: a, d: c, n: n } }
sum Maybe { No, Yes(Own), }
fn pick(c: bool, x: Own, y: Own) -> Own { if (c) { close(y); x } else { close(x); y } }
fn turns(o: Own, n: u8) -> Own { loop (i = u8(0), x = o) { if (i < n) { let y = again(x); continue(i + u8(1), y); } else { break x; } } }
fn make(v: u8) -> Maybe { match try_allocate_one<N>() { None => { Maybe::No }, Some(g) => { Maybe::Yes(own(g, v)) }, } }
fn give(g: OneBacking) -> unit { let OneBacking { allocation, raw } = g; deallocate(allocation, raw) }
'''
O='match try_allocate_one<N>() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; let d0 = lifetime_domain(); let sl = into_slot<N>(raw); let p = loan_read(d0) { |t| initialize(sl, N { k: u8(1), next: Option<ptr<N>>::None }, t) }; let o0 = Own { r: p, a: allocation, d: d0, n: u8(0) }; '
def prog(k,n):
    if k=='渡して返す': b=O+''.join(f'let o{i+1} = pass(o{i}); ' for i in range(n))+f'close(o{n}) }}, }}'
    if k=='Domainを返す': b='let d0 = lifetime_domain(); '+''.join(f'let d{i+1} = echo(d{i}); ' for i in range(n))+f'finalize_domain(d{n})'
    if k=='Domainを並べて返す': b=''.join(f'let d{i} = echo(lifetime_domain()); finalize_domain(d{i}); ' for i in range(n))+'unit'
    if k=='確保を終える': b=''.join('match try_allocate_one<N>() { None => { unit }, Some(g) => { give(g) }, }; ' for i in range(n))+'unit'
    if k=='作って終える': b=''.join(O+'close(o0) }, }; ' for i in range(n))+'unit'
    for z,f in(('作り直す','again'),('Domainも作り直す','fresh')):
        if k==z: b=O+''.join(f'let o{i+1} = {f}(o{i}); ' for i in range(n))+f'close(o{n}) }}, }}'
    if k=='くり返す関数': b=O+''.join(f'let o{i+1} = turns(o{i}, u8(2)); ' for i in range(n))+f'close(o{n}) }}, }}'
    if k=='1つを選ぶ': b=O+''.join(f'let o{i+1} = match try_allocate_one<N>() {{ None => {{ o{i} }}, Some(g) => {{ pick(true, o{i}, own(g, u8(1))) }}, }}; ' for i in range(n))+f'close(o{n}) }}, }}'
    if k=='変種で返す': b=''.join('match make(u8(1)) { No => { unit }, Yes(z) => { close(z) }, }; ' for i in range(n))+'unit'
    if k=='語Bで作って終える': b=''.join('match try_allocate_one<N>() { None => { unit }, Some(g) => { close(own(g, u8(1))) }, }; ' for i in range(n))+'unit'
    return H+'fn main() -> unit { '+b+' }\n'
def run(b,f,*o):
    if os.path.exists('/tmp/lg/o.c'): os.remove('/tmp/lg/o.c')
    p=subprocess.Popen([b,*o,f],stdout=-3,stderr=subprocess.PIPE); e=p.stderr.read(); _,s,r=os.wait4(p.pid,0); p.returncode=0
    return f'{r.ru_utime+r.ru_stime:.2f}s {r.ru_maxrss//1024}MB'+('' if not s else ' '+e.decode().split('[')[-1].split(']')[0])
for k in(sys.argv.pop(1).split(',') if ',' in sys.argv[1] else ('渡して返す','Domainを返す','Domainを並べて返す','確保を終える','作って終える')):
    for n in(25,50,100,199):
        f='/tmp/lg/l.nl'; open(f,'w').write(prog(k,n))
        print(k,n,*[' | '.join((run(b,f,'--check'),run(b,f,'--emit-c17-to','/tmp/lg/o.c'))) for b in sys.argv[1:]],sep='  || ')
