# 型を、輪の中の関数の本体の中だけで初めて使う241本。実行ファイルと export(c) の両方
#   python3 typesin.py ASanの版 UBSanの版
import os,itertools,subprocess,random,sys
from concurrent.futures import ThreadPoolExecutor
# 型を、輪の中の関数の本体の中だけで初めて使う。関数ごとに違う型、同じ型、順番ちがい
B=[('arr','let g = Array<usize,3>{n, usize(5), usize(6)}; let v = loan_read(g) { |z| read(element(array_span(z), usize(1))) }; assert(v == usize(5));'),
('arr2','let g = Array<Array<usize,2>,2>{Array<usize,2>{n, n}, Array<usize,2>{usize(1), usize(2)}}; unit;'),
('opt','let o = Option<W>::Some(W { a: n, b: usize(2) }); match o { None => { assert(false); }, Some(w) => { assert(w@b == usize(2)); }, };'),
('optarr','let o = Option<bool>::None; match o { None => { unit }, Some(w) => { assert(false); unit }, };'),
('sum','let s = V::P(W { a: n, b: usize(3) }); match s { P(w) => { assert(w@b == usize(3)); }, Q => { assert(false); }, };'),
('heap','match try_heap_array<W>(usize(4)) { None => { unit }, Some(h) => { release_heap(h) }, };'),
('heap2','match try_heap_array<u32>(usize(2)) { None => { unit }, Some(h) => { release_heap(h) }, };'),
('nest','let y = Y { w: W { a: n, b: usize(4) }, o: usize(1) }; let q = y@w; assert(q@b == usize(4));'),
('node','match try_allocate_one<Node>() { None => { unit }, Some(w1) => { let OneBacking { allocation, raw } = w1; deallocate(allocation, raw) }, };'),
('node2','match try_allocate_one<Leaf>() { None => { unit }, Some(w1) => { let OneBacking { allocation, raw } = w1; deallocate(allocation, raw) }, };'),
('span','let g = Array<u16,4>{u16(1), u16(2), u16(3), u16(4)}; let v = loan_read(g) { |z| let s = subspan(array_span(z), usize(1), usize(2)); read(element(s, usize(1))) }; assert(v == u16(3));')]
os.makedirs("/tmp/f2557ty",exist_ok=True)
D='struct W { a: usize, b: usize }\nstruct Y { w: W, o: usize }\nsum V { P(W), Q, }\nstruct Node { next: Option<ptr<Node>>, payload: u8 }\nstruct Leaf { v: u32 }\n'
def prog(bs,x):
    k=len(bs); r=D+''.join(f'{x if i==0 else ""}fn f{i}(n: usize) -> usize {{ {b[1]} if (n == usize(0)) {{ return usize(0); }} else {{ unit }}; let r = f{(i+1)%k}(n - usize(1)); if (r < usize(1000)) {{ r + usize(1) }} else {{ r }} }}\n' for i,b in enumerate(bs))
    return r+('' if x else 'fn main() -> unit { let a = f0(usize(9)); assert(a <= usize(9)); unit }\n')
R=random.Random(7); J=[[b] for b in B]+[list(p) for p in itertools.permutations(B,2)]+[R.sample(B,R.randint(3,9)) for _ in range(120)]
def one(a):
    i,bs=a; d=f'/tmp/f2557ty/{i}'; res=[]
    for x in('','export(c) '):
        open(d+'.nl','w').write(prog(bs,x)); outs=[]
        for k in sys.argv[1:3]:
            q=subprocess.run([k,*(['--emit-c-library',d+'lib'] if x else []),d+'.nl'],capture_output=True,text=True)
            outs.append(q.stdout)
            if q.returncode or 'Sanitizer' in q.stderr or 'runtime error' in q.stderr: return ' '.join(b[0] for b in bs),x,q.returncode,q.stderr[:700]
        if x: src=d+'m.c'; open(src,'w').write(f'#include "{d}lib.h"\nint main(void){{return f0(9)!=9;}}\n'); fs=[src,d+'lib.c']
        else: src=d+'.c'; open(src,'w').write(outs[0]); fs=[src]
        q=subprocess.run(['gcc-14','-w','-std=c17','-O1','-fsanitize=address,undefined','-fno-sanitize-recover=all',*fs,'-o',d+'x'],capture_output=True,text=True)
        if q.returncode: return ' '.join(b[0] for b in bs),x,'gcc',q.stderr[:500]
        q=subprocess.run([d+'x'],capture_output=True,text=True)
        if q.returncode: return ' '.join(b[0] for b in bs),x,'実行',q.returncode,q.stderr[:500]
bad=0
with ThreadPoolExecutor(4) as p:
    for r in p.map(one,enumerate(J)):
        if r: bad+=1; bad<6 and print(*r)
print(len(J),'本×2 失敗',bad)
