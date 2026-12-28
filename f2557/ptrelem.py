"""再帰の関数だけが、配列の要素の ref から作れる ptr（#2557）。担当と別の例。
python3 ptrelem.py newlangc [-v] [-o 通った物を書くフォルダ]
同じ本体を、再帰か（再/普）× 渡す物（局所の場所/配列の要素）で見る。危ない本体は4つとも断る。良い対照が通ることで、断る理由が形の未対応でないことを確かめる"""
import sys,subprocess,tempfile,re
from concurrent.futures import ThreadPoolExecutor
K=sys.argv[1]
OOB='{ let v = read(element(s, k)); unit }'      # k に範囲の条件は無い
OK='{ unit }'
PRE='''struct T { x: usize, y: usize }
struct B { items: HeapArray<usize>, count: usize }
fn relay(p: ptr<usize>) -> ptr<usize> { p }
fn mk(r: ref<read,usize>) -> ptr<usize> { ptr_from_ref(r) }
fn two(r: ref<read,usize>, q: ref<read,usize>) -> bool { let p = ptr_from_ref(r); let w = ptr_from_ref(q); let x = addr(p); let y = addr(w); x == y }
'''
AD='let p = ptr_from_ref(a); let q = ptr_from_ref(b); let x = addr(p); let y = addr(q); '
R2='a: ref<read,usize>, b: ref<read,usize>'; W1='a: ref<write,usize>'; RW='a: ref<write,usize>, b: ref<read,usize>'
def node(mid,end='q'): return 'let p = ptr_from_ref(a); match try_allocate_one<usize>() { None => { unit }, Some(g) => { let OneBacking { allocation, raw } = g; let al = allocation; let sl = into_slot<usize>(raw); let d = lifetime_domain(); let q = loan_read(d) { |z| initialize(sl, usize(3), z) }; '+mid+' let em = loan_exclusive_read(d) { |z| destroy('+end+', z) }; let rw = erase_slot<usize>(em); finalize_domain(d); deallocate(al, rw); unit }, };'
C=[ # 名前, 危ない(1)/安全(0), 引数, 本体（$ に再帰）
('同じ番地なら範囲外',1,R2,AD+f'if (x == y) {OOB} else {{ unit }};'),
('同じ番地なら範囲外(!=)',1,R2,AD+f'if (x != y) {{ unit }} else {OOB};'),
('違う番地なら範囲外',1,R2,AD+f'if (x != y) {OOB} else {{ unit }};'),
('番地の比較の対照',0,R2,AD+f'if (x == y) {OK} else {{ unit }};'),
('番地をboolに入れる',1,R2,AD+f'let e = x == y; if (e) {OOB} else {{ unit }};'),
('関数で比べる',1,R2,f'let e = two(a, b); if (e) {OOB} else {{ unit }};'),
('関数で比べる対照',0,R2,f'let e = two(a, b); if (e) {OK} else {{ unit }};'),
('同じ番地なら値も同じ、とは言えない古い値',1,W1,f'let p = ptr_from_ref(a); let v0 = read(a); store(a, usize(7)); let v1 = read(a); if (v0 == v1) {{ unit }} else {OOB};'),
('ptrを作っても値の事実は消えない対照',0,W1,'store(a, usize(7)); let p = ptr_from_ref(a); let v = read(a); let w = v - usize(7);'),
('呼出しの後の値の事実',1,W1,'store(a, usize(7)); let p = ptr_from_ref(a); $; let v = read(a); let w = v - usize(7);'),
('呼出しの後の値の対照',0,W1,'store(a, usize(7)); let p = ptr_from_ref(a); $; store(a, usize(7)); let v = read(a); let w = v - usize(7);'),
('余りで割る',1,W1,'let p = ptr_from_ref(a); let x = addr(p); let u = x; let m = u % usize(8); let w = usize(9) / m;'),
('余りの対照',0,W1,'let p = ptr_from_ref(a); let x = addr(p); let u = x; let m = u % usize(8);'),
('自分のDomainで読む',1,W1,'let p = ptr_from_ref(a); let d = lifetime_domain(); loan_read(d) { |z| let r = ref_from_ptr(read, p, z); let v = read(r); unit }; finalize_domain(d);'),
('Domainの対照',0,W1,'let p = ptr_from_ref(a); let d = lifetime_domain(); loan_read(d) { |z| let v = usize(1); unit }; finalize_domain(d);'),
('渡されたDomainで読む',1,W1+', d: ref<read,LifetimeDomain>','let p = ptr_from_ref(a); let r = ref_from_ptr(read, p, d); let v = read(r);'),
('渡されたDomainで壊す',1,W1+', d: ref<read,LifetimeDomain>','let p = ptr_from_ref(a); let r = destroy(p, d);'),
('確保した物の対照',0,W1,node('let v = loan_read(d) { |z| let r = ref_from_ptr(read, q, z); read(r) };')),
('確保した物のDomainで p を読む',1,W1,node('let v = loan_read(d) { |z| let r = ref_from_ptr(read, p, z); read(r) };')),
('uncheckedで q を読む対照',0,W1,node('let v = loan_read(d) { |z| let r = unchecked ref_from_ptr(read, q, z); read(r) };')),
('p か q のどちらかを読む',1,W1,node('let e = k < usize(1); let t = if (e) { p } else { q }; let v = loan_read(d) { |z| let r = ref_from_ptr(read, t, z); read(r) };')),
('同じ番地なら p を読む',1,W1,node('let x = addr(p); let y = addr(q); let v = loan_read(d) { |z| if (x == y) { let r = ref_from_ptr(read, p, z); read(r) } else { usize(0) } };')),
('p か q のどちらかを壊す',1,W1,node('let e = k < usize(1); let t = if (e) { p } else { q };',end='t')),
('p か q のどちらかを見るだけの対照',0,W1,node('let e = k < usize(1); let t = if (e) { p } else { q }; let x = addr(t);')),
('p を壊す',1,W1,node('',end='p')),
('p を取り出す',1,W1,node('').replace('destroy(q, z)','take(p, z)')),
('structに入れて持つ対照',0,W1,'let p = ptr_from_ref(a); let h = Option<ptr<usize>>::Some(p); match h { None => { unit }, Some(m) => { let x = addr(m); unit }, };'),
('structに入れてCopyする対照',0,W1,'let h = ptr_from_ref(a); let g = h; let x = addr(g); let y = addr(h);'),
('中継の対照',0,W1,'let p = ptr_from_ref(a); let q = relay(p); let x = addr(q);'),
('関数の答えのptrの対照',0,W1,'let g = give(a); let x = addr(g);'),
('ptrで入れ替え後に読む(loanの中)',1,W1,'let p = ptr_from_ref(a); let r = unchecked ref_from_ptr(read, p, p); let v = read(r);'),
('uintptrを要素に書く',0,W1+', o: span<write,usize>','let p = ptr_from_ref(a); let x = addr(p); if (usize(0) < len(o)) { store(element(o, usize(0)), usize(1)); } else { unit };'),
('別の場所への書込みの後も添字は同じ対照',0,RW,'let k0 = read(b); if (k0 < len(s)) { let p = ptr_from_ref(a); store(a, k); let k1 = read(b); let v = read(element(s, k1)); unit } else { unit };'),
('くり返しの中で作る対照',0,W1,'let c = loop (i = usize(0)) { if (i >= usize(3)) { break i; } else { unit }; let p = ptr_from_ref(a); continue(i + usize(1)); };'),
]
def text(sig,body,rec,elem):
    names=[x.split(':')[0].strip() for x in re.split(r',\s*(?=\w+:)',sig)]
    call='f('+', '.join(names)+', s, k, n - u32(1))'
    tail=f'if (n == u32(0)) {{ unit }} else {{ {call} }}' if rec else 'unit'
    b=body.replace('$',f'if (n == u32(0)) {{ unit }} else {{ {call}; }}' if rec else 'store(a, usize(0))')
    extra='fn give(a: ref<write,usize>) -> ptr<usize> { ptr_from_ref(a) }\n' if 'give(' in body else ''
    f=PRE+extra+f'fn f({sig}, s: span<read,u8>, k: usize, n: u32) -> unit {{ {b} {tail} }}\n'
    dom='LifetimeDomain' in sig; o=', o: span<write' in sig; ex='exclusive' in sig
    def args(A,B): return ', '.join({'a':A,'b':B,'d':'z','o':'o'}[x] for x in names)
    same='b: ref' in sig and 'a: ref<read' in sig
    if elem:
        inner=f'let e = element(w, i); f({args("e","e" if same else "g")}, s, k, u32(2)); unit'
        if 'a: ref<write' in sig and 'b: ref' in sig: inner=f'let e = element(w, i); loan_read(y) {{ |g| f(e, g, s, k, u32(2)) }}; unit'
        core=f'if (i < len(w)) {{ {inner} }} else {{ unit }}'
        head='w: span<%s,usize>, '%('read' if same else 'write')
        pre='let y = usize(3); '
    else:
        head=''; pre='let x = usize(1); let y = usize(3); '
        core=('loan_read(x) { |e| f(e, e, s, k, u32(2)) }' if same else 'loan_write(x) { |e| loan_read(y) { |g| f(e, g, s, k, u32(2)) } }' if 'b: ref' in sig else f'loan_write(x) {{ |e| f({args("e","e")}, s, k, u32(2)) }}')
    if dom: core=f'let d0 = lifetime_domain(); {"loan_exclusive_read" if ex else "loan_read"}(d0) {{ |z| {core} }}; finalize_domain(d0); unit'
    return f+f'fn top({head}{"o: span<write,usize>, " if o else ""}s: span<read,u8>, i: usize, k: usize) -> unit {{ {pre}{core} }}\nfn main() -> unit {{ unit }}\n'
def one(j):
    (n,bad,sig,body),rec,elem=j; t=text(sig,body,rec,elem)
    with tempfile.NamedTemporaryFile('w',suffix='.nl') as h:
        h.write(t); h.flush(); r=subprocess.run([K,'--check',h.name],capture_output=True,text=True)
    m=re.search(r':(\d+):\d+-[\d:]+: error\((\w+)\)\[([^\]]+)\]',r.stderr)
    return r.returncode==0,(m.group(3)+'@'+m.group(1) if m else r.stderr[:60]),t
J=[(c,rec,el) for c in C for rec in(1,0) for el in(0,1)]
if __name__=='__main__':
    with ThreadPoolExecutor(4) as ex: R=list(ex.map(one,J))
    wrong=0
    for i,c in enumerate(C):
        r=R[4*i:4*i+4]; w=c[1] and any(x[0] for x in r); wrong+=bool(w)
        print('!!!' if w else '   ','危' if c[1] else '良',c[0],'|',' '.join(f'{k}:{"通る" if x[0] else x[1]}' for k,x in zip(('再局','再要','普局','普要'),r)))
        if '-v' in sys.argv and w: print(r[1][2])
    if '-o' in sys.argv:
        import os; o=sys.argv[sys.argv.index('-o')+1]; os.makedirs(o,exist_ok=True)
        for i,x in enumerate(R):
            if x[0]: open(f'{o}/{i}.nl','w').write(x[2])
    print(len(C),'組 誤受理',wrong)
