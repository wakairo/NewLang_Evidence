"""渡した物の出所 × 本体の操作で、再帰にした時と、しない時の判定を比べる（#2557）。 orig.py NEWLANGC [-v]"""
import subprocess,sys,tempfile,collections,itertools
from concurrent.futures import ThreadPoolExecutor
K=sys.argv[1]
D='''struct Tok { kind: usize, n: usize }
struct Out { tok: Tok, k: usize }
struct Own { toks: HeapArray<Tok>, outs: HeapArray<Out>, nums: HeapArray<usize>, tok: Tok, k: usize }
fn tok() -> Tok { Tok { kind: usize(1), n: usize(2) } }
fn out() -> Out { Out { tok: tok(), k: usize(1) } }
fn mkptr(r: ref<read,usize>) -> ptr<usize> { ptr_from_ref(r) }
fn wr(r: ref<write,usize>) -> unit { store(r, usize(5)) }
fn go(r: ref<write,usize>) -> unit { let p = ptr_from_ref(r); }
'''
def heap(body): return 'match try_heap_array<Tok>(usize(2)) { None => { unit }, Some(ht) => { match try_heap_array<Out>(usize(2)) { None => { release_heap(ht); }, Some(ho) => { match try_heap_array<usize>(usize(2)) { None => { release_heap(ht); release_heap(ho); }, Some(hn) => { let o = Own { toks: ht, outs: ho, nums: hn, tok: tok(), k: usize(1) }; loan_write(o) { |w| '+body+' }; let Own { toks, outs, nums, tok: t9, k: k9 } = o; release_heap(toks); release_heap(outs); release_heap(nums); }, } }, } }, }'
def el(s,use,ix='i'): return 'let sp = array_span(%s); if (%s < len(sp)) { let e = element(sp, %s); %s } else { unit }'%(s,ix,ix,use)
# origins by type; CALL uses @ for the ref
O={
'usize':{'local':'let v = usize(1); loan_write(v) { |e| @e }','field':'let v = tok(); loan_write(v) { |w| @w@n }','elem':'let v = Array<usize,2>{usize(1),usize(2)}; loan_write(v) { |w| '+el('w','@e')+' }','elem0':'let v = Array<usize,2>{usize(1),usize(2)}; loan_write(v) { |w| '+el('w','@e','usize(1)')+' }',
 'elemfield':'let v = Array<Tok,2>{tok(),tok()}; loan_write(v) { |w| '+el('w','@e@n')+' }','heap':heap(el('w@nums','@e')),'heapfield':heap(el('w@toks','@e@n')),'ownfield':heap('@w@k'),
 'payload':'let v = Option<usize>::Some(usize(1)); loan_write(v) { |w| match w { None => { unit }, Some(e) => { @e }, } }'},
'Tok':{'local':'let v = tok(); loan_write(v) { |e| @e }','field':'let v = out(); loan_write(v) { |w| @w@tok }','elem':'let v = Array<Tok,2>{tok(),tok()}; loan_write(v) { |w| '+el('w','@e')+' }','heap':heap(el('w@toks','@e')),'heapfield':heap(el('w@outs','@e@tok')),'ownfield':heap('@w@tok')},
'Out':{'local':'let v = out(); loan_write(v) { |e| @e }','elem':'let v = Array<Out,2>{out(),out()}; loan_write(v) { |w| '+el('w','@e')+' }','heap':heap(el('w@outs','@e'))},
'Option<usize>':{'local':'let v = Option<usize>::Some(usize(1)); loan_write(v) { |e| @e }','elem':'let v = Array<Option<usize>,2>{Option<usize>::None,Option<usize>::None}; loan_write(v) { |w| '+el('w','@e')+' }'},
'Array<usize,2>':{'local':'let v = Array<usize,2>{usize(1),usize(2)}; loan_write(v) { |e| @e }','elem':'let v = Array<Array<usize,2>,2>{Array<usize,2>{usize(1),usize(2)},Array<usize,2>{usize(1),usize(2)}}; loan_write(v) { |w| '+el('w','@e')+' }'},
}
N={'none':'','ptr':'let p = ptr_from_ref(%s);','ptrcall':'let p = mkptr(%s);','go':'go(%s);','addr':'let p = ptr_from_ref(%s); let v = addr(p);','ptrread':'let p = ptr_from_ref(%s); let v = loan_read_ptr(p) { |q| read(q) };','ptrwrite':'let p = ptr_from_ref(%s); loan_write_ptr(p) { |q| store(q, usize(4)) };','store':'store(%s, usize(4));','replace':'let v = replace(%s, usize(4));','swap':'let z = usize(1); loan_write(z) { |y| swap(%s, y) };','read':'let v = read(%s);','wr':'wr(%s);'}
B={'usize':{k:(v%'a' if '%' in v else v) for k,v in N.items()},
'Tok':{**{k:(v%'a@n' if '%' in v else v) for k,v in N.items()},'whole':'store(a, tok());','repl':'let v = replace(a, tok());','swapw':'let z = tok(); loan_write(z) { |y| swap(a, y) };','ptrw':'let p = ptr_from_ref(a);','rd':'let v = read(a);'},
'Out':{**{k:(v%'a@k' if '%' in v else v) for k,v in N.items()},'deep':'let q = a@tok; let p = ptr_from_ref(q@n);','whole':'store(a, out());','repl':'let v = replace(a, out());','ptrw':'let p = ptr_from_ref(a);'},
'Option<usize>':{'match':'match a { None => { unit }, Some(e) => { store(e, usize(2)) }, };','matchptr':'match a { None => { unit }, Some(e) => { let p = ptr_from_ref(e); unit }, };','whole':'store(a, Option<usize>::None);','repl':'let v = replace(a, Option<usize>::None);','ptrw':'let p = ptr_from_ref(a);','swapw':'let z = Option<usize>::None; loan_write(z) { |y| swap(a, y) };','rd':'let v = read(a);'},
'Array<usize,2>':{'span':'let s = array_span(a); if (usize(1) < len(s)) { store(element(s, usize(1)), usize(2)); } else { unit };','whole':'store(a, Array<usize,2>{usize(1),usize(1)});','repl':'let v = replace(a, Array<usize,2>{usize(1),usize(1)});','ptrw':'let p = ptr_from_ref(a);','rd':'let v = read(a);','elptr':'let s = array_span(a); if (usize(1) < len(s)) { let p = ptr_from_ref(element(s, usize(1))); } else { unit };','copy':'let s = array_span(a); let t = array_span(a); if (len(s) == len(t)) { copy_elements(s, t); } else { unit };'}}
def run(a):
    t,o,b,acc=a; r=[]
    for tail in ('f(a, n - u32(1))','unit'):
        src=D+f'fn f(a: ref<{acc},{t}>, n: u32) -> unit {{ {B[t][b]} if (n == u32(0)) {{ unit }} else {{ {tail} }} }}\nfn top(i: usize) -> unit {{ {O[t][o].replace("@w","f(w",1).replace("@e","f(e",1) if False else sub(O[t][o])}; }}\nfn main() -> unit {{ top(usize(1)) }}\n'
        with tempfile.NamedTemporaryFile('w',suffix='.nl') as h:
            h.write(src); h.flush(); e=subprocess.run([K,'--check',h.name],capture_output=True,text=True).stderr
        l=[x for x in e.split('\n') if 'error' in x]; r.append(l[0].split('error',1)[1][:110] if l else '')
    return a,r,src
import re
def sub(s): return re.sub(r'(?<![\w@])@([\w@]+)',r'f(\1, u32(3))',s)
J=[(t,o,b,acc) for t in O for o in O[t] for b in B[t] for acc in ('write','read')]
c=collections.Counter()
with ThreadPoolExecutor(4) as p:
    for a,(rec,plain),src in p.map(run,J):
        k='同じ合否' if bool(rec)==bool(plain) else '再帰だけ断る' if rec else '再帰だけ通る'
        c[k,bool(plain)]+=1
        if k=='再帰だけ通る' or '-v' in sys.argv: print(k,a,'|',plain,'|',rec)
print(len(J),dict(c))
