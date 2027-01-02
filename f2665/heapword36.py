"""順4：持ち主（Own）と HeapArray<u8> を一緒に受け取る関数。「渡した配列がそのまま返る」と言う時に、中身・長さ・取り替えを言い落とさないか。
usage: heapword36.py コンパイラ…   heapword36.py show 番号"""
import sys,subprocess,collections
from concurrent.futures import ThreadPoolExecutor
OP='Option<ptr<N>>'
H=f'struct N {{ k: u8, next: {OP} }}\nstruct Own {{ r: ptr<N>, a: Allocation, d: LifetimeDomain, n: u8 }}\nstruct Buf {{ h: HeapArray<u8>, u: usize }}\n'
CL='fn close(o: Own) -> unit { let Own { r, a, d, n } = o; let e = loan_exclusive_read(d) { |z| destroy(r, z) }; deallocate(a, erase_slot<N>(e)); finalize_domain(d) }\n'
wr=lambda h,v:f'loan_write({h}) {{ |w| let p = array_span(w); if (usize(0) < len(p)) {{ store(element(p, usize(0)), {v}) }} else {{ unit }} }}; '
# 名前: (文, 中身がどうなる('同','3','9','不明'), 長さ)
new=lambda n,t='hh':f'let {t} = match try_heap_array<u8>(usize({n})) {{ None => {{ h }}, Some(q) => {{ release_heap(h); q }}, }}; '
F={'そのまま':('','同','同'),'9を書く':(wr('h','u8(9)'),'9','同'),'3を書く':(wr('h','u8(3)'),'3','同'),'条件で9':(f'if (c) {{ {wr("h","u8(9)")}unit }} else {{ unit }}; ','9?','同'),
   '短い物に替える':(new(1),'替','短'),'長い物に替える':(new(8),'替','長'),'条件で短く':(f'let hh = if (c) {{ {new(1,"h1")}h1 }} else {{ h }}; ','替','短')}
E={'先に閉じる':('close(o); ','','',''),'後で閉じる':('','close(o); ','',''),'道で違う':('if (c) { close(o); } else { close(o); }; ','','','')}
R={'配列だけ':('HeapArray<u8>','h','let h2 = k; '),'積':('Buf','Buf { h: h, u: usize(4) }','let Buf { h: h2, u: u2 } = k; ')}
A=lambda o:f'let t = Array<u8,4> {{ u8(1), u8(2), u8(3), u8(4) }}; let z = loan_read(t) {{ |zz| read(element(array_span(zz), usize({o}))) }}; '
U={'なし':'','中身を番号に':'let x = loan_read(h2) { |s| let p = array_span(s); if (usize(0) < len(p)) { read(element(p, usize(0))) } else { u8(0) } }; '+A('x'),
   '番号3で読む':'let x = loan_read(h2) { |s| read(element(array_span(s), usize(3))) }; '}
L=[(f,e,r,u,i) for f in F for e in E for r in R for u in U for i in(2,9)]
def text(x):
    f,e,r,u,i=x; a,b=E[e][:2]; T,v,o=R[r]; v=v.replace('h: h,','h: hh,') if 'let hh' in F[f][0] and r=='積' else 'hh' if 'let hh' in F[f][0] else v
    return H+CL+f'fn f(o: Own, h: HeapArray<u8>, c: bool) -> {T} {{ {a}{F[f][0]}{b}{v} }}\n'+f'''export(c) fn go(c: bool) -> u8 {{ match try_allocate_one<N>() {{ None => {{ u8(0) }}, Some(g) => {{ let OneBacking {{ allocation: a0, raw: w0 }} = g; let s0 = into_slot<N>(w0); let d0 = lifetime_domain();
 let r0 = loan_read(d0) {{ |t| initialize(s0, N {{ k: u8(1), next: {OP}::None }}, t) }}; let o = Own {{ r: r0, a: a0, d: d0, n: u8(0) }};
 match try_heap_array<u8>(usize(4)) {{ None => {{ close(o); u8(0) }}, Some(h) => {{ loan_write(h) {{ |w| store(element(array_span(w), usize(0)), u8({i})) }}; let k = f(o, h, c); {o}{U[u]}release_heap(h2); u8(1) }}, }} }}, }} }}
fn main() -> unit {{ unit }}
'''
def bad(x):
    f,e,r,u,i=x; c,l=F[f][1:]
    if u=='中身を番号に': return c=='9' or c=='9?' or c in('同','替') and i==9
    if u=='番号3で読む': return l=='短'
    return False
def run(a): return subprocess.run([a[0],'--check','/dev/stdin'],input=text(L[a[1]]),capture_output=True,text=True)
if __name__=='__main__':
    if sys.argv[1]=='show': print(text(L[int(sys.argv[2])])); sys.exit()
    for K in sys.argv[1:]:
        with ThreadPoolExecutor(4) as p: r=list(p.map(run,[(K,i) for i in range(len(L))]))
        C=collections.Counter(('悪' if bad(x) else '良','受理' if q.returncode==0 else q.stderr.split('[')[-1].split(']')[0]) for x,q in zip(L,r))
        print(K[-20:],'!!! 誤受理' if C['悪','受理'] else '誤受理 0',[i for i,(x,q) in enumerate(zip(L,r)) if bad(x) and q.returncode==0][:5],dict(C))
