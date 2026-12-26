# 確保した節の欄を指すポインタ（PR 2563 の cf2885a4）。節2つと持ち主2つを置き、貸出の組合せを変える。ok は動かし、bad の受理は !!!
#   python3 ptrheap.py newlangc…
import sys
sys.argv,K=[sys.argv[0]],sys.argv[1:]
import ptrfield as F
D='''struct R { m: u8, n: u16 }
struct Q { x: u8, r: R }
struct P { a: u8, q: Q }
fn mk(k: u8)->P { P{a:k,q:Q{x:k,r:R{m:k,n:u16(9)}}} }
fn get(p: ptr<u8>, d: ref<read,LifetimeDomain>)->u8 { let r = ref_from_ptr(read, p, d); read(r) }
'''
def node(i,inner): return f'match try_allocate_one<P>() {{ None => {{ unit }}, Some(b{i}) => {{ let OneBacking {{ allocation, raw }} = b{i}; let al{i} = allocation; let vc{i} = into_slot<P>(raw); let d{i} = lifetime_domain(); let h{i} = loan_read(d{i}) {{ |s| initialize(vc{i}, mk(u8({i})), s) }}; {inner} }}, }}'
def end(i,after=''): return f'let em{i} = loan_exclusive_read(d{i}) {{ |e| destroy(h{i}, e) }}; {after} let fu{i} = erase_slot<P>(em{i}); finalize_domain(d{i}); deallocate(al{i}, fu{i}); '
FLD={'a':'w@a','x':'let q = w@q; q@x','m':'let q = w@q; let r = q@r; r@m'}
def take(i,f,acc='read'):
    *pre,l=FLD[f].split('; '); return f'let z{i} = loan_read(d{i}) {{ |s| let w = ref_from_ptr({acc}, h{i}, s); '+''.join(x+'; ' for x in pre)+f'ptr_from_ref({l}) }}; '
rd=lambda z,d,v:f'let o{z}{d} = loan_read(d{d}) {{ |s| get(z{z}, s) }}; assert(o{z}{d} == u8({v})); '
di=lambda z,d,v:f'let v{z}{d} = loan_read(d{d}) {{ |s| let r = ref_from_ptr(read, z{z}, s); read(r) }}; assert(v{z}{d} == u8({v})); '
def progs():
    w=lambda b:D+f'fn go()->unit {{ {b} }}\nfn main()->unit {{ go() }}\n'
    for f in FLD:
        for n,r in(('関数',rd),('直接',di)):
            yield f'{f}/{n}/1つ/ok',w(node(1,take(1,f)+r(1,1,1)+end(1)+'unit')),False
            yield f'{f}/{n}/壊した後/bad',w(node(1,take(1,f)+end(1,r(1,1,1))+'unit')),True
            two=lambda b:w(node(1,node(2,take(1,f)+take(2,f)+b+end(2)+end(1)+'unit')).replace(', }','; let q9 = unit; q9, }') if 0 else node(1,'let vv = '+'unit; '+take(1,f)+'%s'+end(1)+'unit'))
            both=node(1,take(1,f)+'let zz = {'+node(2,take(2,f)+'@@'+end(2)+'unit')+'}; '+end(1)+'unit')
            yield f'{f}/{n}/2つ/ok',w(both.replace('@@',r(1,1,1)+r(2,2,2))),False
            yield f'{f}/{n}/2つの後/ok',w(both.replace('@@',r(2,2,2)).replace('}; let em1','}; '+r(1,1,1)+'let em1')),False
            yield f'{f}/{n}/別の持ち主/bad',w(both.replace('@@',r(1,2,1))),True
            yield f'{f}/{n}/別の持ち主2/bad',w(both.replace('@@',r(2,1,2))),True
            st='let t9 = loan_read(d1) { |s| let w = ref_from_ptr(write, h1, s); store(w, mk(u8(8))) }; '
            yield f'{f}/{n}/書いた後/ok',w(node(1,take(1,f)+st+r(1,1,8)+end(1)+'unit')),False
            sf='let t9 = loan_read(d1) { |s| let w = ref_from_ptr(write, h1, s); '+FLD[f].rsplit('; ',1)[0]*(f!='a')+('; ' if f!='a' else '')+f'store({FLD[f].rsplit("; ",1)[-1]}, u8(7)) }}; '
            yield f'{f}/{n}/欄を書いた後/ok',w(node(1,take(1,f)+sf+r(1,1,7)+end(1)+'unit')),False
import collections
from concurrent.futures import ThreadPoolExecutor
for k in K:
    with ThreadPoolExecutor(4) as ex: R=list(ex.map(lambda a:F.run(k,*a),progs()))
    G=collections.defaultdict(list); [G[r,n.rsplit('/',1)[1]].append(n) for n,r in R]
    print(k); [print('  ',a,len(n),n[:2]) for a,n in G.items()]
