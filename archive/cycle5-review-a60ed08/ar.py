"""Cycle 5: lp5.py's programs with array elements written and read at an index known only from a guard, mostly outside a loop.
Same independent evaluator. Usage: ar.py COMPILER TAG FROM TO"""
import sys, collections, os
from concurrent.futures import ThreadPoolExecutor
import lp5
G=lp5.G; wr0,rd0,loop0=G.wr,G.rd,G.loop
def guard(s):
    b=s.r.choice([1,2,3,3,3,3,4]); q=s.r.random()
    if q<.8: return f'k < usize({b})',f'k < {b}'
    return f'k <= usize({b-1})',f'k <= {b-1}'
def wr(s):
    if s.r.random()<.5: return wr0(s)
    nm=s.r.choice('mn'); e=s.a(); g=guard(s); two=s.r.random()<.3
    t=s.f('t'); u=s.f('u')
    s.o(f'if ({g[0]}) {{',f'if {g[1]}:'); s.d+=1
    if s.r.random()<.7: s.o(f'store(element(array_span({nm}), k), {e[0]});',f'{nm}[ix(k,3)] = {e[1]}')
    else: s.o(f'let {t} = replace(element(array_span({nm}), k), {e[0]});',f'{t} = {nm}[ix(k,3)]; {nm}[k] = {e[1]}')
    if two:
        o='n' if nm=='m' else 'm'
        s.o(f'let {u} = read(element(array_span({nm}), k));',f'{u} = {nm}[k]')
        s.o(f'store(element(array_span({o}), k), {u});',f'{o}[k] = {u}')
    s.o('unit','pass'); s.d-=1
    if s.r.random()<.3:
        i=s.r.randrange(3); h=s.a()
        s.o('} else {','else:'); s.d+=1; s.o(f'store(element(array_span({nm}), usize({i})), {h[0]});',f'{nm}[{i}] = {h[1]}'); s.o('unit','pass'); s.d-=1; s.o('};','pass')
    else: s.o('} else { unit };','pass')
def rd(s):
    if s.r.random()<.75: return rd0(s)
    nm=s.r.choice('mn'); v=s.f('v'); g=guard(s); k=s.K()
    s.o(f'let {v} = if ({g[0]}) {{ read(element(array_span({nm}), k)) }} else {{ u8({k}) }};',f'{v} = {nm}[ix(k,3)] if {g[1]} else {k}'); s.v.append(v)
def loop(s):
    if s.r.random()<.35: loop0(s)
    else:
        for _ in range(s.r.randrange(2,5)): s.st()
G.wr,G.rd,G.loop=wr,rd,loop
src=lp5.prog
_exec=exec
# lp5.prog evaluates in its own namespace: give it ix.
code=open(lp5.__file__).read().replace('ns=dict(ck=ck,dv=dv)','ns=dict(ck=ck,dv=dv,ix=ix)')
start=code.index('def prog('); end=code.index("if __name__")
exec(code[start:end],lp5.__dict__)
if __name__=='__main__':
    N,tag,a,b=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); os.makedirs('/tmp/ev/r4/w',exist_ok=True)
    with ThreadPoolExecutor(4) as ex: R=list(ex.map(lp5.one,[(s,N,tag) for s in range(a,b)]))
    print(tag,collections.Counter((r[1],'illegal' if r[2] else 'legal') for r in R))
    for l in(0,1): print(['legal','illegal'][l],collections.Counter(r[3] for r in R if r[1]=='reject' and r[2]==bool(l)).most_common(9))
    for r in [r for r in R if r[1] in('UNSOUND','CCFAIL','WRONG','c17stop')][:12]: print(r)
