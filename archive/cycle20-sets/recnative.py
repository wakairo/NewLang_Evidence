"""recnative.py COMPILER SEED COUNT: the good programs of recref.py (not `mark`) that COMPILER accepts, run as C (gcc -O2, ASan and UBSan) and in the interpreter:
the same results. A Pank function `go(a, k)` makes the arrays, fills them from k, calls the recursion, and adds what it left in the arrays to the number; arrays are always released."""
import sys,subprocess,tempfile,pathlib,re
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent)); import recref; pank=recref.pank
CALL={'walk':'f(n, a, usize(6))','reach':'f(n, array_span(b@data), a)','reach_loop':'f(n, array_span(b@data), a)','evaluate':'match f(n, a, usize(6)) { None => { usize(77) }, Some(v) => { v }, }','compare':'if (f(n, n, a)) { usize(1) } else { usize(0) }','memo':'f(n, p@count, a, usize(6))',
 'filler':'f(n, b, usize(0))','parse':'f(b, usize(6))','deeper':'f(b, a, usize(4))','exchange':'f(b, a, usize(3))','twins':'f(b, p@spare, usize(4))','inside':'f(p, usize(4))','clash':'f(b, p@spare, a, usize(3))','part':'f(p, p@spare, a, usize(3))','divisor':'f(b, a, usize(4))'}
IN=[(a,k) for a in(0,1,2,3,4,5,2**64-1) for k in(0,1,2,3,5,7)]
def go(fam):
    return f'''export(c) fn go(a: usize, k: usize) -> usize {{
    match try_heap_array<u8>(usize(4)) {{ None => {{ usize(99) }}, Some(d) => {{
    match try_heap_array<usize>(usize(5)) {{ None => {{ release_heap(d); usize(99) }}, Some(x) => {{
    match try_heap_array<u8>(usize(5)) {{ None => {{ release_heap(d); release_heap(x); usize(99) }}, Some(m) => {{
    match try_heap_array<u8>(usize(1)) {{ None => {{ release_heap(d); release_heap(x); release_heap(m); usize(99) }}, Some(e) => {{
        let all = Pair {{ net: Net {{ data: d, next: x, root: k, limit: usize(3) }}, bag: Bag {{ data: m, used: usize(0), step: usize(1) }}, spare: Bag {{ data: e, used: usize(0), step: usize(1) }}, count: k % usize(8) }};
        let v = loan_write(all) {{ |p|
            let n = p@net; let b = p@bag;
            {{ let z = array_span(n@next); loop (i = usize(0)) {{ if (i >= len(z) || i > usize(9)) {{ break unit; }} else {{ store(element(z, i), {{ i * {{ k % usize(8) }} + usize(1) }} % usize(6)); continue(i + usize(1)); }} }}; }};
            let v = {CALL[fam]};
            let q = p@bag; let g = p@spare; let y = array_span(q@data); let x = array_span(g@data);
            let e = if (len(y) > usize(0)) {{ usize(read(element(y, usize(0)))) }} else {{ usize(0) }};
            let c = if (len(x) > usize(0)) {{ usize(read(element(x, usize(0)))) }} else {{ usize(0) }};
            {{ v % usize(1000) }} + {{ e + c }} * usize(1000) + {{ len(y) % usize(8) + {{ len(x) % usize(8) }} * usize(8) }} * usize(1000000) + {{ read(q@used) % usize(50) }} * usize(100000000)
        }};
        let Pair {{ net, bag, spare, count }} = all;
        let Net {{ data: d1, next: x1, root: r1, limit: l1 }} = net;
        let Bag {{ data: d2, used: u2, step: s2 }} = bag;
        let Bag {{ data: d3, used: u3, step: s3 }} = spare;
        release_heap(d1); release_heap(x1); release_heap(d2); release_heap(d3);
        v
    }}, }} }}, }} }}, }} }}, }}
}}
'''
MAIN='#include <stdio.h>\n#include <stdint.h>\n#include "lib.h"\nint main(void){static const uint64_t v[][2]={'+','.join(f'{{{a}u,{k}u}}' for a,k in IN)+'};for(unsigned i=0;i<sizeof v/sizeof*v;i++)printf("%llu\\n",(unsigned long long)go(v[i][0],v[i][1]));}\n'
def one(j):
    c,seed,i=j; fam,kind,F=recref.make(seed*1000003+i)
    if fam not in CALL: return None
    t=re.sub(r'fn top\(.*\n','',F['good'][1])+go(fam)
    with tempfile.TemporaryDirectory() as d:
        d=pathlib.Path(d); (d/'a.nl').write_text(t); q=subprocess.run([c,'--emit-c-library',str(d/'lib'),str(d/'a.nl')],capture_output=True,text=True)
        if q.returncode: return i,fam,'refused' if 'P11-REC' in q.stderr or kind=='write' and re.search(r'(SPAN|INTEGER|USIZE|HEAP)-',q.stderr) else 'REFUSED',next((l for l in q.stderr.split('\n') if 'error' in l),q.stderr[:200])[-160:]
        (d/'m.c').write_text(MAIN); want=[]
        p=pank.Program(t)
        for a,k in IN: want.append(str(p.call('go',[('usize',a),('usize',k)])[1]))
        for o in(['-O2'],['-O1','-g','-fsanitize=address,undefined','-fno-sanitize-recover=all']):
            b=subprocess.run(['gcc','-std=c17',*o,'-I.','m.c','lib.c','-o','x'],cwd=d,capture_output=True,text=True)
            if b.returncode: return i,fam,'cc',b.stderr[:300]
            r=subprocess.run(['./x'],cwd=d,capture_output=True,text=True)
            if r.returncode or r.stdout.split()!=want: return i,fam,'WRONG',(o[0],r.returncode,r.stderr[:300],r.stdout.split()[:8],want[:8])
    return i,fam,'right',len(set(want))
if __name__=='__main__':
    c,s,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
    with ProcessPoolExecutor(4) as ex: R=[x for x in ex.map(one,[(c,s,i) for i in range(n)]) if x]
    import collections; print(collections.Counter((x[1],x[2]) for x in R)); print([x for x in R if x[2]!='right'][:5]); print('different results in one program:',sorted({x[3] for x in R if x[2]=='right'}))
