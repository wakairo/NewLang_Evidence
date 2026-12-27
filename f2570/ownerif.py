# 両腕が同じ持ち主を返す if（#2476、PR 2575）。腕の中の書き込み・確保・解放を総当たりで混ぜ、合流の後で、書かれたかもしれない値を添字に使う。
#   python3 ownerif.py main 候補     添字は、どちらかの腕の値が8以上なら危険。受理した物はCでも動かし、値と解放を確かめる
import sys,itertools,subprocess,tempfile,re,collections,os
from concurrent.futures import ThreadPoolExecutor
HEAD='''struct Node { next: Option<ptr<Node>>, payload: u8 }
struct Lease { p: ptr<Node>, a: Allocation, d: LifetimeDomain }
struct Part { p: ptr<Node>, a: Allocation }
struct Box { v: u8, k: u8 }
'''
def wr(d,p,v): return f'loan_read({d}) {{ |x| let r = ref_from_ptr(write, {p}, x); replace(r@payload, u8({v})) }}'
def rd(d,p): return f'loan_read({d}) {{ |x| let r = ref_from_ptr(read, {p}, x); read(r@payload) }}'
# 持ち主: (作る, 返す名前, 前の持ち主で節1を読む domain, 取り出す)
OWN={
 'Lease2':('let l = Lease { p: p2, a: a2, d: d2 };','l','d1','let Lease { p: q2, a: b2, d: e2 } = m;','b2','e2'),
 'Part1':('let l = Part { p: p1, a: a1 };','l','d1','let Part { p: q1, a: b1 } = m;','a2','d2'),
 'Part2':('let l = Part { p: p2, a: a2 };','l','d1','let Part { p: q2, a: b2 } = m;','b2','d2'),
 'Alloc1':('','a1','d1','let b1 = m;','a2','d2'),
 'Dom2':('','d2','d1','let e2 = m;','a2','e2'),
 'Dom1':('','d1','d1','let e1 = m;','a2','d2'),
 'Stor':('','raw3','d1','let c3 = m;','a2','d2'),
}
EFF={ # 名前: (文, 変える先, 値)
 'none':('',None,0),
 'node1':(f"let o = {wr('d1','p1',9)};",'node1',9),
 'node1s':(f"let o = {wr('d1','p1',3)};",'node1',3),
 'node2':(f"let o = {wr('d2','p2',9)};",'node2',9),
 'loc':('let o = loan_write(c) { |z| replace(z, u8(9)) };','loc',9),
 'loc3':('let o = loan_write(c) { |z| replace(z, u8(3)) };','loc',3),
 'box':('let o = loan_write(b) { |z| replace(z@v, u8(9)) };','box',9),
 'arr':('let o = loan_write(g) { |z| replace(element(array_span(z), usize(1)), u8(9)) };','arr',9),
 'heap':('let o = loan_write(h) { |z| replace(element(array_span(z), usize(0)), u8(9)) };','heap',9),
 'other':(f"match try_allocate_one<Node>() {{ None => {{ unit }}, Some(w) => {{ let OneBacking {{ allocation: y, raw: z }} = w; deallocate(y, z); unit }} }};",None,0),
 'link':('let o = loan_read(d1) { |x| let r = ref_from_ptr(write, p1, x); replace(r@next, Option<ptr<Node>>::Some(p1)) };','link',1),
}
READ={'node1':lambda D1,D2:rd(D1,'p1'),'node2':lambda D1,D2:rd(D2,'p2'),'loc':lambda *_:'c','box':lambda *_:'b@v','arr':lambda *_:'loan_read(g) { |z| read(element(array_span(z), usize(1))) }','heap':lambda *_:'loan_read(h) { |z| read(element(array_span(z), usize(0))) }','link':lambda D1,D2:rd(D1,'p1')}
FORM={'plain':'{e} {l}','rename':'{e} let q = {l}; q','nest':'if (n < usize(1)) {{ {e} {l} }} else {{ {e} {l} }}','late':'let q = {l}; {e} q'}
def progs():
    for o,(mk,l,_,un,A2,D2) in OWN.items():
        for x,y in itertools.product(EFF,EFF):
            if x==y=='none' and 0: continue
            T={t for t in(EFF[x][1],EFF[y][1]) if t} or {'node1','loc'}
            for t in sorted(T):
                for f in FORM:
                    D1='e1' if o=='Dom1' else 'd1'; A1='b1' if o in('Part1','Alloc1') else 'a1'; R3='c3' if o=='Stor' else 'raw3'
                    val=[EFF[z][2] if EFF[z][1]==t and t!='link' else 1 for z in(x,y)]
                    ex,ey=EFF[x][0],EFF[y][0]
                    r=READ[t](D1,D2)
                    body=f'''{mk} let m = if (n < usize(2)) {{ {FORM[f].format(e=ex,l=l)} }} else {{ {FORM['plain'].format(e=ey,l=l)} }}; {un}
  let got = {r}; let i = usize(got); let want = if (n < usize(2)) {{ u8({val[0]}) }} else {{ u8({val[1]}) }}; assert(got == want);
  let z8 = loan_read(g) {{ |z| read(element(array_span(z), i)) }};
  release_heap(h);
  let k1 = loan_exclusive_read({D1}) {{ |x| destroy(p1, x) }}; let f1 = erase_slot<Node>(k1); finalize_domain({D1}); deallocate({A1}, f1);
  let k2 = loan_exclusive_read({D2}) {{ |x| destroy(p2, x) }}; let f2 = erase_slot<Node>(k2); finalize_domain({D2}); deallocate({A2}, f2);
  deallocate(a3, {R3}); unit'''
                    t0=HEAD+f'''fn work(n: usize) -> unit {{
 match try_allocate_one<Node>() {{ None => {{ unit }}, Some(w1) => {{ let OneBacking {{ allocation: a1, raw: raw1 }} = w1;
 match try_allocate_one<Node>() {{ None => {{ deallocate(a1, raw1); unit }}, Some(w2) => {{ let OneBacking {{ allocation: a2, raw: raw2 }} = w2;
 match try_allocate_one<Node>() {{ None => {{ deallocate(a1, raw1); deallocate(a2, raw2); unit }}, Some(w3) => {{ let OneBacking {{ allocation: a3, raw: raw3 }} = w3;
 match try_heap_array<u8>(usize(2)) {{ None => {{ deallocate(a1, raw1); deallocate(a2, raw2); deallocate(a3, raw3); unit }}, Some(h) => {{
  let s1 = into_slot<Node>(raw1); let d1 = lifetime_domain(); let p1 = loan_read(d1) {{ |x| initialize(s1, Node {{ next: Option<ptr<Node>>::None, payload: u8(1) }}, x) }};
  let s2 = into_slot<Node>(raw2); let d2 = lifetime_domain(); let p2 = loan_read(d2) {{ |x| initialize(s2, Node {{ next: Option<ptr<Node>>::None, payload: u8(1) }}, x) }};
  let c = u8(1); let b = Box {{ v: u8(1), k: u8(1) }}; let g = Array<u8,8>{{u8(0), u8(1), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)}};
  let h0 = loan_write(h) {{ |z| replace(element(array_span(z), usize(0)), u8(1)) }};
  {body} }} }} }} }} }} }} }} }}
}}
fn main() -> unit {{ work(usize(0)); work(usize(1)); work(usize(3)); unit }}
'''
                    yield (o,x,y,t,f),max(val)>=8,t0
def one(a):
    n,bad,t=a; out=[]
    with tempfile.TemporaryDirectory() as d:
        s=d+'/x.nl'; open(s,'w').write(t)
        for k in sys.argv[1:]:
            q=subprocess.run([k,'--emit-c17-to',d+'/x.c',s],capture_output=True,text=True)
            if q.returncode: m=re.search(r'\[([\w-]+)\]',q.stderr); out.append(m[1] if q.returncode==3 else f'!!!落ちた{q.returncode}'); continue
            r='受理'
            if not bad:
                g=subprocess.run(['gcc-14','-O1','-fsanitize=address,undefined','-fno-sanitize-recover=all',d+'/x.c','-o',d+'/x'],capture_output=True,text=True)
                r='受理' if not g.returncode and not subprocess.run([d+'/x'],capture_output=True).returncode else '!!!動かない'
            out.append(('!!!危険な' if bad else '')+r); os.path.exists(d+'/x.c') and os.remove(d+'/x.c')
    return n,bad,out,t
if __name__=='__main__':
    C=[collections.Counter() for _ in sys.argv[1:]]; seen=set()
    with ThreadPoolExecutor(4) as ex:
        for n,bad,out,t in ex.map(one,progs()):
            for i,r in enumerate(out):
                C[i]['危険' if bad else '安全',r]+=1
                if '!!!' in r and (i,r,n[0]) not in seen: seen.add((i,r,n[0])); print(i,r,n); open(f'/tmp/w/own-{i}-{n[0]}.nl','w').write(t)
    for c in C: print(dict(c))
    
