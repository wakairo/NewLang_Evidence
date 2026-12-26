# 局所の struct を指すポインタからの貸出 `loan_read_ptr`（PR 2564）。!!! は危険なのに受理か、動かして異常
#   python3 ptrloan.py newlangc…
import sys,subprocess,re,tempfile,itertools
T='struct Q { x: u8, y: u8 }\nstruct P { a: u8, q: Q }\nstruct Node { next: Option<ptr<Node>>, v: u8 }\nfn rd(r: ref<read,Node>)->u8 { read(r@v) }\nfn cp(r: ref<read,P>)->P { read(r) }\n'
N='Node{next:Option<ptr<Node>>::None,v:u8(7)}'; L=f'let t={N}; let p=loan_read(t){{|r| ptr_from_ref(r)}}; '
SP='let s=P{a:u8(1),q:Q{x:u8(2),y:u8(3)}}; let p=loan_read(s){|r| ptr_from_ref(r)}; '
m=lambda b,f='':T+f+f'fn main()->unit {{ {b} unit }}\n'
R='loan_read_ptr(p){|r| read(r@v)}'
C={
'read/ok':m(L+f'let x={R}; assert(x == u8(7));'),
'write-then/ok':m(L+f'let o=loan_write(t@v){{|w| replace(w,u8(1))}}; let x={R}; assert(x == u8(1)); let z=u8(5) / x;'),
'write-then-stale/bad':m(L+f'let o=loan_write(t@v){{|w| replace(w,u8(0))}}; let x={R}; let z=u8(5) / x;'),
'write-whole-stale/bad':m(L+f'loan_write(t){{|w| store(w@v,u8(0))}}; let x={R}; let z=u8(5) / x;'),
'write-inside/bad':m(L+'let x=loan_read_ptr(p){|r| loan_write(t){|w| store(w@v,u8(0))}; u8(5) / read(r@v)};'),
'write-inside-field/bad':m(L+'let x=loan_read_ptr(p){|r| let o=loan_write(t@v){|w| replace(w,u8(0))}; u8(5) / read(r@v)};'),
'under-write/bad':m(L+'let x=loan_write(t){|w| store(w@v,u8(0)); loan_read_ptr(p){|r| u8(5) / read(r@v)}};'),
'under-write-seen/bad':m(L+'let x=loan_write(t){|w| loan_read_ptr(p){|r| store(w@v,u8(0)); u8(5) / read(r@v)}};'),
'write-via/bad':m(L+'let x=loan_read_ptr(p){|r| store(r@v,u8(1)); u8(1)};'),
'escape/bad':m(L+'let r=loan_read_ptr(p){|r| r}; let x=read(r@v);'),
'escape-field/bad':m(L+'let r=loan_read_ptr(p){|r| r@v}; let x=read(r);'),
'ptr-out/ok':m(L+'let q=loan_read_ptr(p){|r| ptr_from_ref(r)}; let x=loan_read_ptr(q){|r| read(r@v)}; assert(x == u8(7));'),
'ended-block/bad':m(f'let p={{ {L} p }}; let x={R};'),
'ended-loop/bad':m(f'let t0={N}; let p0=loan_read(t0){{|r| ptr_from_ref(r)}}; let p=loop (i=usize(0)) {{ let t={N}; let p1=loan_read(t){{|r| ptr_from_ref(r)}}; if (i < usize(1)) {{ continue(i + usize(1)); }} else {{ break p1; }} }}; let x={R};'),
'ended-fn/bad':m(f'let p=mk(); let x={R};',f'fn mk()->ptr<Node> {{ {L} p }}\n'),
'ended-link/bad':m(f'let h={N}; {{ {L} let o=loan_write(h@next){{|w| replace(w,Option<ptr<Node>>::Some(p))}}; o; unit }}; let l=h@next; match l {{ None => {{ unit }}, Some(p) => {{ let x={R}; unit }}, }};'),
'ended-arm/bad':m(f'let t0={N}; let p0=loan_read(t0){{|r| ptr_from_ref(r)}}; let p=if (usize(0) < usize(1)) {{ {L} p }} else {{ p0 }}; let x={R};'),
'copied/ok':m(L+f'let u=t; let x={R}; let k=u@v; assert(k == x);'),
'shadow/ok':m(L+f'let y={{ let t=Node{{next:Option<ptr<Node>>::None,v:u8(9)}}; {R} }}; assert(y == u8(7));'),
'next-lap/bad':m(f'let t={N}; let p=loan_read(t){{|r| ptr_from_ref(r)}}; let d=loop (i=usize(0)) {{ if (i < usize(2)) {{ let x={R}; let z=u8(5) / x; loan_write(t){{|w| store(w@v,u8(0))}}; continue(i + usize(1)); }} else {{ break unit; }} }};'),
'arm-write/bad':T+f'fn f(c: bool)->u8 {{ {L} if (c) {{ loan_write(t){{|w| store(w@v,u8(0))}} }} else {{ unit }}; let x={R}; u8(5) / x }}\nfn main()->unit {{ let k=f(true); unit }}\n',
'self-link/ok':m(L+f'let o=loan_write(t@next){{|w| replace(w,Option<ptr<Node>>::Some(p))}}; o; let l=loan_read_ptr(p){{|r| read(r@next)}}; match l {{ None => {{ unit }}, Some(q) => {{ let y=loan_read_ptr(q){{|r| read(r@v)}}; assert(y == u8(7)); unit }}, }};'),
'self-link-write/bad':m(L+f'let o=loan_write(t@next){{|w| replace(w,Option<ptr<Node>>::Some(p))}}; o; let l=loan_read_ptr(p){{|r| read(r@next)}}; loan_write(t){{|w| store(w@v,u8(0))}}; match l {{ None => {{ unit }}, Some(q) => {{ let y=loan_read_ptr(q){{|r| read(r@v)}}; let z=u8(5) / y; unit }}, }};'),
'two/bad':T+f'fn f(c: bool)->u8 {{ {L} let t2=Node{{next:Option<ptr<Node>>::None,v:u8(0)}}; let p2=loan_read(t2){{|r| ptr_from_ref(r)}}; let p3=if (c) {{ p }} else {{ p2 }}; let x=loan_read_ptr(p3){{|r| read(r@v)}}; u8(5) / x }}\nfn main()->unit {{ let k=f(true); unit }}\n',
'param/bad':T+'fn f(p: ptr<Node>)->u8 { loan_read_ptr(p){|r| read(r@v)} }\nfn main()->unit { unit }\n',
'param-call':m(L+'let x=f(p); assert(x == u8(7));','fn f(p: ptr<Node>)->u8 { loan_read_ptr(p){|r| read(r@v)} }\n'),
'nested-product/ok':m(SP+'let x=loan_read_ptr(p){|r| let z=read(r); let q=z@q; q@x}; assert(x == u8(2));'),
'nested-product-write/bad':m(SP+'loan_write(s){|w| store(w@q,Q{x:u8(0),y:u8(0)})}; let x=loan_read_ptr(p){|r| let z=read(r); let q=z@q; u8(5) / q@x};'),
'call/ok':m(SP+'let z=loan_read_ptr(p){|r| cp(r)}; let k=z@a; assert(k == u8(1));'),
'call-node/ok':m(L+'let x=loan_read_ptr(p){|r| rd(r)}; assert(x == u8(7));'),
'ptr-field/bad':m(SP+'let pf=loan_read(s@a){|r| ptr_from_ref(r)}; loan_write(s@a){|w| store(w,u8(0))}; let x=loan_read_ptr(pf){|r| u8(5) / read(r)};'),
'array/bad':m('let t=Array<u8,2>{u8(1),u8(2)}; let p=loan_read(t){|r| ptr_from_ref(r)}; let x=loan_read_ptr(p){|r| read(element(array_span(r),usize(2)))};'),
}
def run(k,t):
    with tempfile.TemporaryDirectory() as d:
        open(d+'/i.nl','w').write(t); f=lambda *a:subprocess.run(a,capture_output=True,text=True); q=f(k,'--check',d+'/i.nl')
        if q.returncode: x=re.search(r'\((\w+)\)\[([\w-]+)\]',q.stderr); return x[2] if x else 'CRASH '+q.stderr[:200]
        if f(k,'--emit-c17-to',d+'/o.c',d+'/i.nl').returncode: return 'OK Cにならない'
        for cc in(('gcc-14','-O1','-fsanitize=address,undefined','-fno-sanitize-recover=all'),('gcc-14','-O3'),('clang','-O3')):
            q=f(cc[0],'-std=c17','-w',*cc[1:],d+'/o.c','-o',d+'/o')
            if q.returncode: return 'OK CCFAIL '+q.stderr[:200]
            q=f(d+'/o')
            if q.returncode or q.stderr: return 'OK 壊れた '+q.stderr[:100]
        return 'OK'
if __name__=='__main__':
    for n,t in C.items():
        R=[run(k,t) for k in sys.argv[1:]]; g=n.split('/')[-1]
        print('!!!' if any(r[:2]=='OK' and (g=='bad' or r!='OK') for r in R) else ' x ' if g=='ok' and R[-1]!='OK' else '   ',n,R)
