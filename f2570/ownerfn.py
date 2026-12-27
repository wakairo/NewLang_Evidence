# 両腕が同じ持ち主を返す関数（PR 2575）。関数が仮引数の ref・span・別の節へ書き、呼ぶ側がその後の値を添字に使う。ownerif.py と同じ数え方。
import sys,itertools,re
import ownerif
HEAD=ownerif.HEAD
W={'none':('',None,1),'st9':('store(w, u8(9));','v',9),'st3':('store(w, u8(3));','v',3),'k9':('store(k, u8(9));','k',9),'rp':('let o = replace(w, u8(9));','v',9),
 'sp':('store(element(s, usize(1)), u8(9));','s',9),'both':('store(w, u8(9)); store(k, u8(9));','vk',9),
 'nd':('let o = loan_read(d0) { |x| let r = ref_from_ptr(write, p0, x); replace(r@payload, u8(9)) };','nd',9)}
OW={'Alloc':('Allocation','a1','a1'),'Dom':('LifetimeDomain','d9','d9'),'Stor':('Storage<Node>','raw1','raw1')}
SH={'tail':'if (n < usize(2)) {{ {x} l }} else {{ {y} l }}','ret':'if (n < usize(2)) {{ {x} return l; }} else {{ {y} return l; }}','one':'if (n < usize(2)) {{ {x} return l; }} else {{ {y} unit }}; l','let':'let q = if (n < usize(2)) {{ {x} l }} else {{ {y} l }}; q','loop':'loop (i = usize(0)) {{ if (i < n) {{ if (n < usize(2)) {{ {x} return l; }} else {{ {y} return l; }} }} else {{ {y} break l; }} }}','brk':'loop (i = usize(0)) {{ if (i < n) {{ continue(i + usize(1)); }} else {{ let m = if (n < usize(2)) {{ {x} l }} else {{ {y} l }}; break m; }} }}'}
def progs():
    for o,(T,a,_) in OW.items():
        for x,y,sh in itertools.product(W,W,SH):
            if sh=='one' and ('let o' in W[x][0] and 'let o' in W[y][0]) and 0: continue
            for t in('v','k','s','nd'):
                val=[W[z][2] if W[z][1] and (t==W[z][1] or (W[z][1]=='vk' and t in 'vk')) else 1 for z in(x,y)]
                if sh=='loop': val=[val[1],val[0],val[1]]  # n=0 は else、1 は x、3 は y
                # 使う仮引数だけを置く。使わない仮引数が断られて全部が落ちるのを避ける
                need=''.join(W[z][0] for z in(x,y)); P=[];A=[]
                if '(w' in need or t=='v': P.append('w: ref<write,u8>'); A.append('w')
                if '(k' in need or t=='k': P.append('k: ref<write,u8>'); A.append('k')
                if '(s' in need or t=='s': P.append('s: span<write,u8>'); A.append('array_span(g1)')
                if 'd0' in need: continue
                call=f'pick(l0, n{"".join(", "+q for q in A)})'
                for v,e in (('w','c1'),('k','c2'),('g1','g')):
                    if v in A or (v=='g1' and 'array_span(g1)' in A): call=f'loan_write({e}) {{ |{v}| {call} }}'
                rd={'v':'c1','k':'c2','s':'loan_read(g) { |z| read(element(array_span(z), usize(1))) }','nd':'u8(1)'}[t]
                if t=='nd': continue
                pre={'Alloc':'let l0 = a1;','Dom':'let l0 = lifetime_domain();','Stor':'let l0 = raw1;'}[o]
                fin={'Alloc':'deallocate(m, raw1);','Dom':'finalize_domain(m); deallocate(a1, raw1);','Stor':'deallocate(a1, m);'}[o]
                want=(f'if (n < usize(2)) {{ u8({val[0]}) }} else {{ u8({val[1]}) }}' if len(val)==2 else f'if (n < usize(1)) {{ u8({val[0]}) }} else {{ if (n < usize(2)) {{ u8({val[1]}) }} else {{ u8({val[2]}) }} }}')
                yield (o,x,y,t,sh),max(val)>=8,HEAD+f'''fn pick(l: {T}, n: usize{"".join(", "+q for q in P)}) -> {T} {{ {SH[sh].format(x=W[x][0],y=W[y][0])} }}
fn work(n: usize) -> unit {{
 match try_allocate_one<Node>() {{ None => {{ unit }}, Some(w1) => {{ let OneBacking {{ allocation: a1, raw: raw1 }} = w1; {pre}
  let c1 = u8(1); let c2 = u8(1); let g = Array<u8,8>{{u8(0), u8(1), u8(0), u8(0), u8(0), u8(0), u8(0), u8(0)}};
  let m = {call}; let got = {rd}; let i = usize(got); let want = {want}; assert(got == want);
  let z8 = loan_read(g) {{ |z| read(element(array_span(z), i)) }}; {fin} unit }} }}
}}
fn main() -> unit {{ work(usize(0)); work(usize(1)); work(usize(3)); unit }}
'''
if __name__=='__main__':
    import collections; from concurrent.futures import ThreadPoolExecutor
    C=[collections.Counter() for _ in sys.argv[1:]]; ex1={}
    with ThreadPoolExecutor(4) as ex:
        for n,bad,out,t in ex.map(ownerif.one,progs()):
            for i,r in enumerate(out):
                C[i]['危険' if bad else '安全',r]+=1; ex1.setdefault((i,bad,r,n[4]),(n,t))
                if '!!!' in r: print(i,r,n) if C[i]['危険' if bad else '安全',r]<4 else 0
    for i,c in enumerate(C): print(dict(c))
    for (i,b,r,s),(n,t) in ex1.items():
        if not b and r!='受理': print(i,r,n)
