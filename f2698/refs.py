"""仕様の下書き（PR 2700、#2698）の文の範囲と、コンパイラの受理を並べる。ref の仮引数26種×4と、loan_read_ptr の形。usage: refs.py newlangc"""
import subprocess,re,sys
K=sys.argv[1]
P='''struct N { k: u8 }
struct L { k: u8, next: Option<ptr<L>> }
struct H { d: HeapArray<u8>, n: u8 }
struct O { r: ptr<N>, a: Allocation, d: LifetimeDomain }
struct W { i: N, a: u8 }
sum C { X(u8), Y }
sum G { E, F(O), }
'''
def ck(n,s):
    q=subprocess.run([K,'--check','/dev/stdin'],input=P+s+'\nfn main() -> unit { unit }\n',capture_output=True,text=True); m=re.search(r'\[(.*?)\]',q.stderr); print(f'{n:44}','受理' if q.returncode==0 else m[1])
for t in ['u8','usize','bool','byte','m8','unit','N','W','H','O','C','G','Option<u8>','Option<O>','Option<HeapArray<u8>>','Option<ptr<N>>','ptr<N>','HeapArray<u8>','Allocation','Storage','LifetimeDomain','Array<u8,4>','Array<N,2>','Array<C,2>','span<read,u8>','ref<read,u8>']:
    for m in ['ref<read,','ref<write,','exclusive ref<read,','exclusive ref<write,']: ck(m+t+'>',f'fn f(x: {m}{t}>) -> u8 {{ u8(1) }}')
S='s: ref<read,LifetimeDomain>'
ck('deposit','fn dep(w: ref<write,G>, o: O) -> G { replace(w, G::F(o)) }')
ck('deposit 条件つき','fn dep(w: ref<write,G>, o: O, c: bool) -> G { if (c) { replace(w, G::F(o)) } else { G::F(o) } }')
L='loan_read_ptr(%s) { |r| read(r@k) }'
ck('仮引数の ptr を借りる','fn f(p: ptr<N>) -> u8 { '+L%'p'+' }')
ck('写しの束縛を通す','fn f(p: ptr<N>) -> u8 { let q = p; '+L%'q'+' }')
ck('積の中の ptr','struct Q { p: ptr<N> }\nfn f(x: Q) -> u8 { let Q { p } = x; '+L%'p'+' }')
ck('Option の中の ptr','fn f(x: Option<ptr<N>>) -> u8 { match x { None => { u8(0) }, Some(p) => { '+L%'p'+' }, } }')
ck('自分の局所の ptr','fn f() -> u8 { let n = N { k: u8(1) }; let p = loan_read(n) { |r| ptr_from_ref(r) }; '+L%'p'+' }')
ck('仮引数の ref から作った ptr','fn f(x: ref<read,N>) -> u8 { let p = ptr_from_ref(x); '+L%'p'+' }')
ck('使う仮引数の ptr と、局所の借り','fn f(q: ptr<N>) -> u8 { let n = N { k: u8(1) }; let p = loan_read(n) { |r| ptr_from_ref(r) }; '+L%'p'+' }')
ck('局所と仮引数を選ぶ','fn f(q: ptr<N>, c: bool) -> u8 { let n = N { k: u8(1) }; let p = loan_read(n) { |r| ptr_from_ref(r) }; let z = if (c) { p } else { q }; '+L%'z'+' }')
ck('関数が返した ptr','fn g(p: ptr<N>) -> ptr<N> { p }\nfn f() -> u8 { let n = N { k: u8(1) }; let p = loan_read(n) { |r| ptr_from_ref(r) }; let z = g(p); '+L%'z'+' }')
