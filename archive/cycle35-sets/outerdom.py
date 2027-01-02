#!/usr/bin/env python3
"""Owners that leave their LifetimeDomain outside, in a loop that rebuilds, replaces or exchanges them.
  outerdom.py OUTDIR COMPILER [OLD...]
Axes: one owner or two carried; what a round does; where a copy of a ptr was taken and where it is used; which
value of the loop comes out. Right ones are linked and run under ASan for 24 pairs of numbers."""
import itertools,os,subprocess,sys,re
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
out=sys.argv[1]; os.makedirs(out,exist_ok=True)
H='''struct Page { v: u8 }
struct Own { at: ptr<Page>, mem: Allocation, n: u8 }
'''
def end(o,i): return f'let Own {{ at: at{i}, mem: mem{i}, n: n{i} }} = {o}; let e{i} = loan_exclusive_read(l) {{ |x| destroy(at{i}, x) }}; deallocate(mem{i}, erase_slot<Page>(e{i}));'
def rd(p,i): return f'let r{i} = loan_read(l) {{ |s| let f{i} = ref_from_ptr(read, {p}, s); read(f{i}@v) }}; t{i}'
def new(i,v): # an owner or nothing; the arm None is given by the caller
    return f'let OneBacking {{ allocation: m{i}, raw: w{i} }} = g{i}; let s{i} = into_slot<Page>(w{i}); let p{i} = loan_read(l) {{ |x| initialize(s{i}, Page {{ v: u8({v}) }}, x) }};'
def make(two,step,copy,use,leave):
    """copy: where the copy of the first owner's ptr is taken: before, round. use: after, round (after the step), none
    leave: how it ends: all, lost (one is never ended)"""
    replaced=step in('replace','replaceif','replacefresh'); w=two
    T=[]
    T.append('let l = lifetime_domain(); let g1 = match try_allocate_one<Page>() { None => { finalize_domain(l); return u32(0); }, Some(x) => { x }, };'+new(1,1)+' let o1 = Own { at: p1, mem: m1, n: u8(1) };')
    if w: T.append('let o2 = match try_allocate_one<Page>() { None => { '+end('o1',90)+' finalize_domain(l); return u32(0); }, Some(g2) => { '+new(2,2)+' Own { at: p2, mem: m2, n: u8(2) } }, };')
    if copy=='before': T.append('let Own { at: c, mem: cm, n: cn } = o2; let o3 = Own { at: c, mem: cm, n: cn };' if w and use=='after' else 'let c = p1;')
    pars='i = usize(0), a = o1'+((', b = o3' if copy=='before' and use=='after' else ', b = o2') if w else ''); carry=copy=='carried' 
    if carry: pars+=', c = p1'
    res=['a']+(['b'] if w else [])
    body='if (i >= n) { '+ (end('a',80)+' break b' if w else 'break a')+'; } else { unit }; '
    if carry: body='if (i >= n) { '+f'let q0 = loan_read(l) {{ |s| let f = ref_from_ptr(read, c, s); read(f@v) }}; '*(use=='round')+(end('a',80)+' break b' if w else 'break a')+'; } else { unit }; '
    body+='let Own { at: a1, mem: am, n: an } = a; '
    if copy=='round': body+='let c = a1; '
    alloc=lambda: 'let Own { at: a1, mem: am, n: an } = a; '
    same='Own { at: a1, mem: am, n: an }'
    fresh=f'match try_allocate_one<Page>() {{ None => {{ {same} }}, Some(g5) => {{ let e5 = loan_exclusive_read(l) {{ |x| destroy(a1, x) }}; deallocate(am, erase_slot<Page>(e5)); {new(5,5)} Own {{ at: p5, mem: m5, n: u8(5) }} }}, }}'
    if step=='same': body+=f'let k = {same}; '
    elif step=='number': body+='let k = Own { at: a1, mem: am, n: u8({ i % usize(9) }) }; '
    elif step=='replace': body+=f'let k = {fresh}; '
    elif step=='replaceif': body+=f'let k = if (i == m) {{ {fresh} }} else {{ {same} }}; '
    elif step=='exchange': body+=f'let k = {same}; '
    u='let q = loan_read(l) { |s| let f = ref_from_ptr(read, c, s); read(f@v) }; '
    if use=='round' and not carry: body+=u
    nxt='b, k' if step=='exchange' else ('k, b' if w else 'k')
    if carry: nxt+=', c'
    body+=f'continue(i + usize(1), {nxt});'
    T.append(f'let z = loop ({pars}) {{ {body} }};')
    if use=='after': T.append(u)
    if leave=='all': T.append(end('z',70))
    elif leave=='twice': T.append(end('z',70)+' let e = loan_exclusive_read(l) { |x| destroy(at70, x) };')
    T.append('finalize_domain(l); u32(1)')
    wrong=leave!='all' or ((step=='exchange' if w and use=='after' else replaced) and copy!='none' and use!='none')
    return H+('')+'export(c) fn go(n: usize, m: usize) -> u32 {\n  '+'\n  '.join(T)+'\n}\n',wrong
P=[]
for two,step,copy,use,leave in itertools.product((0,1),('same','number','replace','replaceif','exchange'),('none','before','round','carried'),('none','after','round'),('all','lost','twice')):
    if step=='exchange' and not two: continue
    if (copy=='none')!=(use=='none') or (copy in('round','carried') and use=='after') : continue
    t,w=make(two,step,copy,use,leave); P.append((f'{1+two}.{step}.{copy}.{use}.{leave}',w,t))
MAIN='''#include <stdio.h>
#include <stdlib.h>
#include "l.h"
int main(void){unsigned s=0;for(int n=0;n<6;n++)for(int m=0;m<4;m++)s+=go(n,m);printf("%u\\n",s);return 0;}'''
def check(comp,p,run):
    f=f'{out}/{p[0]}.nl'; r=subprocess.run([comp,'--check',f],capture_output=True,text=True); c=re.search(r'\[([A-Z0-9-]+)\]: ([^\n]{0,60})',r.stderr)
    if r.returncode: return c.group(1) if c else str(r.returncode),f'{r.stderr[:160]}'
    if not run or p[1]: return 'ok',''
    d=f'{out}/{p[0]}.d'; os.makedirs(d,exist_ok=True); x=subprocess.run([comp,'--emit-c-library','l',f],cwd=d,capture_output=True,text=True)
    if x.returncode: return 'ok','NO C'
    open(d+'/m.c','w').write(MAIN); g=subprocess.run('gcc -std=gnu17 -w -g -fsanitize=address,undefined -fno-sanitize-recover=all -I. m.c l*.c -o m && ./m',shell=True,cwd=d,capture_output=True,text=True)
    return 'ok','ran' if g.returncode==0 and g.stdout=='24\n' else 'RAN BADLY '+(g.stderr+g.stdout)[:200]
for n,w,t in P: open(f'{out}/{n}.nl','w').write(t)
print('programs',len(P),'right',sum(not w for _,w,_ in P)); S={}
for k,comp in enumerate(sys.argv[2:]):
    R=S[comp]=list(ThreadPoolExecutor(4).map(lambda p:check(comp,p,k==0),P))
    print(comp); print('  WRONG ACCEPTED',[p[0] for p,r in zip(P,R) if p[1] and r[0]=='ok']); print('  right',Counter((r[0],r[1] if r[0]=='ok' else '') for p,r in zip(P,R) if not p[1]))
    print('  right refused',[(p[0],r[0]) for p,r in zip(P,R) if not p[1] and r[0]!='ok'][:12]); print('  wrong refused with',Counter(r[0] for p,r in zip(P,R) if p[1]).most_common(12))
