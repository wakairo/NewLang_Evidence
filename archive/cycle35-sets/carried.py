#!/usr/bin/env python3
"""A number that a loop carries beside an owner, and replaces. Is the number after the loop (or after an inner
loop, or in the next round) still believed to be the one from before the loop?
  carried.py OUTDIR COMPILER...
Axes: what carries it (nothing, a plain product, a ptr owner, a HeapArray owner), one or two loops, where it is
read, the value at the entry, the new value, how it is replaced. The model says whether the addition (at most 3 fits) can go out of range for some n, m: that decides right and wrong."""
import itertools,os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
out=sys.argv[1]; os.makedirs(out,exist_ok=True)
CARRY={'bare':('','usize(%s)','','','%s'),
 'prod':('struct Own { v: u8, n: usize }','Own { v: u8(1), n: usize(%s) }','v','',''),
 'heap':('struct Own { h: HeapArray<u8>, n: usize }','Own { h: h0, n: usize(%s) }','h','release_heap(h9);',''),
 'ptr':('struct Page { v: u8 }\nstruct Own { at: ptr<Page>, mem: Allocation, life: LifetimeDomain, n: usize }','Own { at: p0, mem: m0, life: l0, n: usize(%s) }','at mem life','let e9 = loan_exclusive_read(life9) { |x| destroy(at9, x) }; deallocate(mem9, erase_slot<Page>(e9)); finalize_domain(life9);','')}
PRE={'bare':'','prod':'','heap':'let h0 = match try_heap_array<u8>(usize(4)) { None => { return u32(0); }, Some(x) => { x }, };',
 'ptr':'let g0 = match try_allocate_one<Page>() { None => { return u32(0); }, Some(x) => { x }, }; let OneBacking { allocation: m0, raw: w0 } = g0; let l0 = lifetime_domain(); let t0 = into_slot<Page>(w0); let p0 = loan_read(l0) { |s| initialize(t0, Page { v: u8(9) }, s) };'}
def opened(c,src,i): 
    if c=='bare': return f'let n{i} = {src};'
    return f'let Own {{ {", ".join(f"{f}: {f}{i}" for f in CARRY[c][2].split())}, n: n{i} }} = {src};'
def built(c,i,num):
    if c=='bare': return num
    return f'Own {{ {", ".join(f"{f}: {f}{i}" for f in CARRY[c][2].split())}, n: {num} }}'
NEW={'small':('{ i % usize(3) }',2),'edge':('{ i % usize(4) }',3),'past':('{ i % usize(5) }',4),'wide':('{ i % usize(200) }',199),'huge':('i',10**9),'grow':None,'none':None}
def programs():
    for c,depth,where,entry,new,how in itertools.product(CARRY,(1,2),('after','next'),(0,3,4),NEW,('always','oneif','early')):
        # the largest value that can be read at the place
        if new=='none': top=entry
        elif new=='grow': top=10**9
        else: top=max(entry,NEW[new][1])
        if how=='early' and depth==1:   # replaced at most once, and then the loop is over
            if where=='next': top=entry
            elif new=='grow': top=entry+1
        bad=top>3
        if new=='none' and how!='always': continue
        val='nX' if new=='none' else '{ nX + usize(1) }' if new=='grow' else NEW[new][0]
        if new=='grow': val='{ if (nX < usize(1000)) { nX + usize(1) } else { usize(0) } }'
        st=opened(c,'k',1); use=lambda i: f' let q{i} = usize(18446744073709551612) + n{i};' 
        u1=use(1) if where=='next' else ''
        nv=val.replace('nX','n1')
        same=built(c,1,'n1'); repl=built(c,1,nv)
        if how=='always': step=f'continue(i + usize(1), {repl});'
        elif how=='oneif': step=f'if (i == m) {{ continue(i + usize(1), {repl}); }} else {{ continue(i + usize(1), {same}); }}'
        else: step=f'if (i == m) {{ break {repl}; }} else {{ continue(i + usize(1), {same}); }}'
        body=f'if (i >= n) {{ break k; }} else {{ unit }}; {st}{u1} {step}'
        init=(CARRY[c][1]%entry)
        if depth==1: lp=f'let z = loop (i = usize(0), k = {init}) {{ {body} }};'
        else: lp=f'let z = loop (j = usize(0), o = {init}) {{ if (j >= m) {{ break o; }} else {{ unit }}; let y = loop (i = usize(0), k = o) {{ {body} }}; continue(j + usize(1), y); }};'
        end=opened(c,'z',9)+(use(9) if where=='after' else '')+' '+CARRY[c][3]
        t=f'{CARRY[c][0]}\nexport(c) fn go(n: usize, m: usize) -> u32 {{\n  {PRE[c]}\n  {lp}\n  {end}\n  u32(1)\n}}\n'
        yield f'{c}.{depth}.{where}.{entry}.{new}.{how}','WRONG' if bad else 'RIGHT',t
P=list(programs())
for n,w,t in P: open(f'{out}/{n}.nl','w').write(t)
print('programs',len(P),'right',sum(w=='RIGHT' for _,w,_ in P))
from collections import Counter
import re
for comp in sys.argv[2:]:
    def ck(p):
        r=subprocess.run([comp,'--check',f'{out}/{p[0]}.nl'],capture_output=True,text=True)
        m=re.search(r'\[([A-Z0-9-]+)\]:',r.stderr); return r.returncode,m.group(1) if m else ''
    with ThreadPoolExecutor(3) as ex: R=list(ex.map(ck,P))
    by=lambda w,ok: Counter(p[0].split('.')[0] for p,r in zip(P,R) if p[1]==w and (r[0]==0)==ok)
    print(comp,'\n  wrong accepted',dict(by('WRONG',True)),[p[0] for p,r in zip(P,R) if p[1]=='WRONG' and r[0]==0][:6])
    print('  right accepted',dict(by('RIGHT',True)),'right refused',dict(by('RIGHT',False)),Counter(r[1] for p,r in zip(P,R) if p[1]=='RIGHT' and r[0]).most_common(4))
    print('  wrong refused with',Counter(r[1] for p,r in zip(P,R) if p[1]=='WRONG' and r[0]).most_common(6))
