"""exits.py [--run] COMPILER...: one program text, with a HeapArray owner and with a ptr owner (#2657, cycle 34).
Every form says who leaves through which edge (the end of an arm, return, break, continue). A form that the HeapArray owner passes has to pass
with the ptr owner, in --check and as C, and both have to give the same numbers with every allocation failing in turn."""
import sys,os,subprocess,tempfile,collections,itertools
from concurrent.futures import ThreadPoolExecutor
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../t38/archive/cycle33-sets'); sys.path.insert(0,P)
import rewrite as W
COMMON='''fn close(s: Slot) -> u8 { match s { Empty => { u8(0) }, Full(k) => { end(k) }, } }
fn pass(s: Slot) -> Slot { s }
fn same(k: Keep) -> Keep { k }
sum Side { Left, Right, }
sum Three { One, Two, Other, }
fn side(c: bool) -> Side { if (c) { Side::Left } else { Side::Right } }
fn three(c: bool, d: bool) -> Three { if (c) { Three::One } else { if (d) { Three::Two } else { Three::Other } } }
'''
TWO='match open(u8(2)) { Empty => { u8(0) }, Full(a) => { match open(u8(3)) { Empty => { end(a) }, Full(b) => { %s }, } }, }'
ONE='match open(u8(2)) { Empty => { u8(0) }, Full(a) => { %s }, }'
F=[]; G2='a: Keep, b: Keep, c: bool, d: bool'; G1='a: Keep, c: bool, d: bool'; GS='s: Slot, c: bool, d: bool'
def fn(name,sig,ret,body,pre=''):
    use={'Keep':'end','Slot':'close','u8':'{ let q = ','Two':'two'}[ret]
    def put(call): return f'let r = {call}; '+('r' if ret=='u8' else f'{use}(r)')
    call={G2:'f(a, b, c, d)',G1:'f(a, c, d)',GS:'f(open(u8(2)), c, d)'}[sig]
    F.append((name,pre+f'fn f({sig}) -> {ret} {{ {body} }}\n',{G2:TWO,G1:ONE,GS:'%s'}[sig]%put(call)))
def here(name,frame,body): F.append((name,'',frame%body))
EA='let e1 = end(a); '; EB='let e2 = end(b); '; U=' else { unit }; '
# -- return, two owners
fn('ret then end',G2,'Keep',f'if (c) {{ {EB}return a; }}{U}{EA}b')
fn('ret in else',G2,'Keep',f'if (c) {{ unit }} else {{ {EB}return a; }}; {EA}b')
fn('ret arm value',G2,'Keep',f'if (c) {{ {EB}return a; }} else {{ {EA}b }}')
fn('ret arm let',G2,'Keep',f'let k = if (c) {{ {EB}return a; }} else {{ {EA}b }}; k')
fn('ret both',G2,'Keep',f'if (c) {{ {EB}return a; }} else {{ {EA}return b; }}')
fn('ret twice',G2,'Keep',f'if (c) {{ {EB}return a; }}{U}if (d) {{ {EA}return b; }}{U}{EB}a')
fn('ret same both',G2,'Keep',f'{EB}if (c) {{ return a; }}{U}a')
fn('ret tag',G2,'Keep',f'match side(c) {{ Left => {{ {EB}return a; }}, Right => {{ {EA}b }}, }}')
fn('ret tag unit',G2,'Keep',f'match side(c) {{ Left => {{ {EB}return a; }}, Right => {{ unit }}, }}; {EA}b')
fn('ret tag both',G2,'Keep',f'match side(c) {{ Left => {{ {EB}return a; }}, Right => {{ {EA}return b; }}, }}')
fn('ret three',G2,'Keep',f'match three(c, d) {{ One => {{ {EB}return a; }}, Two => {{ {EA}return b; }}, Other => {{ {EB}a }}, }}')
fn('ret three normal two',G2,'Keep',f'match three(c, d) {{ One => {{ {EB}return a; }}, Two => {{ {EA}b }}, Other => {{ {EB}a }}, }}')
fn('ret slot',G2,'Slot',f'if (c) {{ {EB}return Slot::Full(a); }}{U}{EA}Slot::Full(b)')
fn('ret slot empty',G2,'Slot',f'if (c) {{ {EB}{EA}return Slot::Empty; }}{U}{EA}Slot::Full(b)')
fn('ret slot three',G2,'Slot',f'if (c) {{ {EB}{EA}return Slot::Empty; }}{U}if (d) {{ {EB}return Slot::Full(a); }}{U}{EA}Slot::Full(b)')
fn('ret after pick',G2,'Keep',f'let k = if (c) {{ {EB}a }} else {{ {EA}b }}; if (d) {{ return k; }}{U}k')
fn('ret pick or',G2,'Keep',f'if (d) {{ return if (c) {{ {EB}a }} else {{ {EA}b }}; }}{U}{EA}b')
fn('ret loop',G2,'Keep',f'let n = loop (i = u8(0)) {{ if (i >= u8(3)) {{ break i; }}{U}continue(i + u8(1)); }}; if (c) {{ {EB}return a; }}{U}{EA}b')
# -- return, one owner
fn('one ret',G1,'Slot',f'if (c) {{ return Slot::Full(a); }}{U}{EA}Slot::Empty')
fn('one ret empty',G1,'Slot',f'if (c) {{ {EA}return Slot::Empty; }}{U}Slot::Full(a)')
fn('one ret same',G1,'Keep',f'if (c) {{ return a; }}{U}a')
fn('one ret tag',G1,'Slot',f'match side(c) {{ Left => {{ {EA}return Slot::Empty; }}, Right => {{ Slot::Full(a) }}, }}')
fn('one ret three',G1,'Slot',f'match three(c, d) {{ One => {{ {EA}return Slot::Empty; }}, Two => {{ Slot::Full(a) }}, Other => {{ {EA}Slot::Empty }}, }}')
fn('one ret number',G1,'u8',f'if (c) {{ {EA}return u8(7); }}{U}end(a)')
fn('sum ret',GS,'Slot',f'match s {{ Empty => {{ return Slot::Empty; }}, Full(a) => {{ if (c) {{ return Slot::Full(a); }}{U}{EA}Slot::Empty }}, }}')
fn('sum ret whole',GS,'Slot',f'if (c) {{ return s; }}{U}let n = close(s); Slot::Empty')
fn('sum ret whole same',GS,'Slot',f'if (c) {{ return s; }}{U}s')
fn('sum ret open',GS,'Slot',f'match s {{ Empty => {{ return Slot::Empty; }}, Full(a) => {{ Slot::Full(a) }}, }}')
fn('sum ret keep let',GS,'u8','let k = match s { Empty => { return u8(0); }, Full(a) => { a }, }; end(k)')
# -- an owner past an allocation
O='match open(u8(4)) { Empty => { %s }, Full(z) => { let e9 = end(z); %s }, }'; TRY='match try_allocate_one<u8>() { None => { %s }, Some(g) => { let OneBacking { allocation: m, raw: w } = g; deallocate(m, w); %s }, }'
for n,T in(('open',O),('try',TRY)):
    fn(f'{n} same',G1,'Keep',T%('a','a')); fn(f'{n} slot same',G1,'Slot',T%('Slot::Full(a)','Slot::Full(a)'))
    fn(f'{n} one',G1,'Slot',T%(f'{EA}Slot::Empty','Slot::Full(a)')); fn(f'{n} two',G2,'Keep',T%(f'{EB}a',f'{EA}b'))
    fn(f'{n} two slot',G2,'Slot',T%(f'{EB}Slot::Full(a)',f'{EA}Slot::Full(b)')); fn(f'{n} if in',G2,'Keep',T%(f'{EB}a',f'if (c) {{ {EA}b }} else {{ {EB}a }}'))
    fn(f'{n} ret',G1,'Slot',T%(f'{EA}return Slot::Empty;','Slot::Full(a)')); fn(f'{n} ret two',G2,'Keep',T%(f'{EB}return a;',f'{EA}b')); fn(f'{n} ret in',G2,'Keep',T%(f'{EB}a',f'if (c) {{ {EA}return b; }}{U}{EB}a'))
    fn(f'{n} sum same',GS,'Slot',T%('s','s')); fn(f'{n} end',G1,'u8',T%('end(a)','end(a)')); fn(f'{n} unit',G1,'u8',T%('unit','unit')+'; end(a)')
# -- tag matches
for n,T in(('tag','match side(c) { Left => { %s }, Right => { %s }, }'),('if','if (c) { %s } else { %s }')):
    fn(f'{n} two',G2,'Keep',T%(f'{EB}a',f'{EA}b')); fn(f'{n} same',G1,'Keep',T%('a','a')); fn(f'{n} one',G1,'Slot',T%('Slot::Full(a)',f'{EA}Slot::Empty')); fn(f'{n} sum same',GS,'Slot',T%('s','s'))
    fn(f'{n} two slot',G2,'Slot',T%(f'{EB}Slot::Full(a)',f'{EA}Slot::Full(b)')); fn(f'{n} unit',G2,'Keep',T%('unit','unit')+f'; {EA}b')
    fn(f'{n} in tag',G2,'Keep',f'match side(d) {{ Left => {{ {T%(f"{EB}a",f"{EA}b")} }}, Right => {{ {EB}a }}, }}'); fn(f'{n} in if',G2,'Keep',f'if (d) {{ {T%(f"{EB}a",f"{EA}b")} }} else {{ {EB}a }}')
fn('three two',G2,'Keep',f'match three(c, d) {{ One => {{ {EB}a }}, Two => {{ {EA}b }}, Other => {{ {EB}a }}, }}'); fn('three same',G1,'Keep','match three(c, d) { One => { a }, Two => { a }, Other => { a }, }')
fn('three one',G1,'Slot',f'match three(c, d) {{ One => {{ {EA}Slot::Empty }}, Two => {{ Slot::Full(a) }}, Other => {{ {EA}Slot::Empty }}, }}')
fn('option two',G2,'Keep',f'let t = if (c) {{ Option<u8>::Some(u8(1)) }} else {{ Option<u8>::None }}; match t {{ None => {{ {EB}a }}, Some(x) => {{ {EA}b }}, }}')
# -- made, changed in an arm (18.1e)
MK='open(u8(5))'
fn('made one arm',GS,'Slot',f'if (c) {{ s }} else {{ let n = close(s); {MK} }}'); fn('made both',GS,'Slot',f'let n = close(s); if (c) {{ {MK} }} else {{ open(u8(6)) }}')
fn('made tag',GS,'Slot',f'match side(c) {{ Left => {{ s }}, Right => {{ let n = close(s); {MK} }}, }}'); fn('made ret',GS,'Slot',f'if (c) {{ return s; }}{U}let n = close(s); {MK}')
fn('made ret both',GS,'Slot',f'let n = close(s); if (c) {{ return {MK}; }}{U}open(u8(6))'); fn('made match arm',GS,'Slot',f'match s {{ Empty => {{ {MK} }}, Full(k) => {{ Slot::Full(k) }}, }}')
fn('made match ended',GS,'Slot',f'match s {{ Empty => {{ Slot::Empty }}, Full(k) => {{ let e = end(k); {MK} }}, }}'); fn('made here',GS,'u8',f'let r = if (c) {{ s }} else {{ let n = close(s); {MK} }}; close(r)')
# -- loops
L='loop (%s, i = u8(0)) { %s }'; B='if (i >= u8(3)) { break %s; } else { unit }; '
def lp(name,sig,ret,start,stop,body,after): fn('loop '+name,sig,ret,f'let r0 = {L%(start,B%stop+body)}; '+after)
lp('carry',G1,'Keep','k = a','k','continue(k, i + u8(1));','r0'); lp('carry slot',GS,'Slot','k = s','k','continue(k, i + u8(1));','r0')
lp('cont two',G1,'Keep','k = a','k',f'if (c) {{ continue(k, i + u8(1)); }}{U}continue(k, i + u8(2));','r0'); lp('cont two slot',GS,'Slot','k = s','k',f'if (c) {{ continue(k, i + u8(1)); }}{U}continue(k, i + u8(2));','r0')
lp('cont tag',G1,'Keep','k = a','k','match side(c) { Left => { continue(k, i + u8(1)); }, Right => { continue(k, i + u8(2)); }, }','r0')
lp('cont empty',GS,'Slot','k = s','k',f'if (c) {{ let n = close(k); continue(Slot::Empty, i + u8(1)); }}{U}continue(k, i + u8(1));','r0')
lp('brk two',G1,'Keep','k = a','k',f'if (c) {{ break k; }}{U}continue(k, i + u8(1));','r0'); lp('brk two slot',GS,'Slot','k = s','k',f'if (c) {{ break k; }}{U}continue(k, i + u8(1));','r0')
lp('brk tag',G1,'Keep','k = a','k','match side(c) { Left => { break k; }, Right => { continue(k, i + u8(1)); }, }','r0'); lp('brk empty',GS,'Slot','k = s','k',f'if (c) {{ let n = close(k); break Slot::Empty; }}{U}continue(k, i + u8(1));','r0')
lp('brk pair',G2,'Keep','k = a, m = b','{ let n = end(m); k }',f'if (c) {{ let n = end(k); break m; }}{U}continue(k, m, i + u8(1));','r0'); lp('brk ab',G2,'Keep','t = u8(0)',f'{{ {EB}a }}',f'if (c) {{ {EA}break b; }}{U}continue(t, i + u8(1));','r0')
lp('swap',G2,'Keep','k = a, m = b','{ let n = end(m); k }','continue(m, k, i + u8(1));','r0'); lp('swap if',G2,'Keep','k = a, m = b','{ let n = end(m); k }',f'if (c) {{ continue(m, k, i + u8(1)); }}{U}continue(k, m, i + u8(1));','r0')
lp('ret',G1,'Keep','k = a','k',f'if (c) {{ return k; }}{U}continue(k, i + u8(1));','r0'); lp('ret slot',GS,'Slot','k = s','k',f'if (c) {{ return k; }}{U}continue(k, i + u8(1));','r0')
lp('ret other',G2,'Keep','k = a','k',f'if (c) {{ let n = end(k); return b; }}{U}continue(k, i + u8(1));',f'{EB}r0'); lp('ret outside',G2,'Keep','t = u8(0)','t',f'if (c) {{ {EB}return a; }}{U}continue(t, i + u8(1));',f'{EA}b')
lp('pick in',G2,'Keep','k = a, m = b','{ let n = end(m); k }','let x = if (c) { k } else { k }; continue(x, m, i + u8(1));','r0'); lp('made',GS,'Slot','k = s','k','let n = close(k); continue(open(u8(5)), i + u8(1));','r0')
lp('made if',GS,'Slot','k = s','k',f'if (c) {{ let n = close(k); continue(open(u8(5)), i + u8(1)); }}{U}continue(k, i + u8(1));','r0'); lp('made match',GS,'Slot','k = s','k','let x = match k { Empty => { open(u8(5)) }, Full(z) => { Slot::Full(z) }, }; continue(x, i + u8(1));','r0')
lp('made brk',G1,'Slot','k = Slot::Full(a)','k','let n = close(k); match open(u8(5)) { Empty => { break Slot::Empty; }, Full(z) => { continue(Slot::Full(z), i + u8(1)); }, }','r0')
# -- wrong ones: no answer may be yes
BAD=[]
def bad(*x): fn(*x); BAD.append(F[-1][0])
bad('BAD leak ret',G2,'Keep',f'if (c) {{ return a; }}{U}{EA}b'); bad('BAD leak end',G2,'Keep',f'if (c) {{ {EB}return a; }}{U}b'); bad('BAD ended',G2,'Keep',f'if (c) {{ {EB}{EA}return a; }}{U}{EA}b')
bad('BAD brk leak',G2,'Keep',f'let r0 = loop (i = u8(0)) {{ if (i >= u8(3)) {{ {EB}break a; }}{U}if (c) {{ break b; }}{U}continue(i + u8(1)); }}; r0'); bad('BAD tag leak',G2,'Keep',f'match side(c) {{ Left => {{ a }}, Right => {{ {EA}b }}, }}')
bad('BAD try leak',G2,'Keep',TRY%('a',f'{EA}b')); bad('BAD try ended',G1,'Keep',TRY%(f'{EA}a','a')); bad('BAD cont ended',G1,'Keep',f'let r0 = loop (k = a, i = u8(0)) {{ if (i >= u8(3)) {{ break k; }}{U}if (c) {{ let n = end(k); continue(k, i + u8(1)); }}{U}continue(k, i + u8(1)); }}; r0')
bad('BAD tag ended',G2,'Keep',f'match side(c) {{ Left => {{ {EB}a }}, Right => {{ {EA}{EB}b }}, }}')
DRV='''#include "x.h"
#include <stdio.h>
#include <stdlib.h>
static int left=-1; static long live; void*__real_malloc(size_t); void*__real_calloc(size_t,size_t); void __real_free(void*);
#define G if(left==0){left=-1;return 0;} if(left>0)left--;
void*__wrap_malloc(size_t n){ G void*p=__real_malloc(n); if(p)live++; return p;}
void*__wrap_calloc(size_t a,size_t n){ G void*p=__real_calloc(a,n); if(p)live++; return p;}
void __wrap_free(void*p){ if(p)live--; __real_free(p);}
int main(void){ for(int f=-1;f<9;f++) for(int q=0;q<4;q++){ left=f; live=0; unsigned r=go(q&1,q>>1); left=-1; if(live){printf("LEAK %ld f=%d q=%d\\n",live,f,q); return 9;} printf("%u ",r);} return 0; }'''
def run(k,t,native):
    with tempfile.TemporaryDirectory() as d:
        open(d+'/x.nl','w').write(t); q=subprocess.run([k,'--check',d+'/x.nl'],capture_output=True,text=True,timeout=120); os.mkdir(d+'/o')
        l=subprocess.run([k,'--emit-c-library',d+'/o/x',d+'/x.nl'],capture_output=True,text=True,timeout=120); g=q.stderr+l.stderr; g=g[g.find('[')+1:g.find(']')] if '[' in g else ''; r=''
        if l.returncode==0 and native:
            open(d+'/o/d.c','w').write(DRV); z=subprocess.run(['gcc-14','-O0','-g','-w','-fsanitize=address,undefined','-fno-sanitize-recover=all','-Wl,--wrap=malloc,--wrap=calloc,--wrap=free','x.c','d.c','-o','d'],cwd=d+'/o',capture_output=True,text=True)
            if z.returncode: r='BADC '+z.stderr[:200]
            else: e=subprocess.run([d+'/o/d'],capture_output=True,text=True,timeout=60); r=e.stdout if e.returncode==0 else 'BROKEN '+(e.stdout+e.stderr)[:300]
        return q.returncode,l.returncode,g,r
def text(kind,pre,body): return (W.PTR if kind=='ptr' else W.HEAP)+COMMON+pre+f'export(c) fn go(c: bool, d: bool) -> u8 {{ {body} }}\nfn main() -> unit {{ unit }}\n'
if __name__=='__main__':
    native='--run' in sys.argv; K=[a for a in sys.argv[1:] if a[:2]!='--']; J=[(k,n,kind,text(kind,p,b)) for k in K for n,p,b in F for kind in('heap','ptr')]
    with ThreadPoolExecutor(4) as pool: R=dict(zip([j[:3] for j in J],pool.map(lambda j: run(j[0],j[3],native),J)))
    for n,_,_ in F:
        row=[]
        for k in K:
            h,p=R[k,n,'heap'],R[k,n,'ptr']; f=lambda r:'ok' if r[:2]==(0,0) else 'check only' if r[0]==0 else r[2]
            note='' if not(native and h[3] and p[3]) else ' SAME' if h[3]==p[3] else ' DIFFER '+h[3][:80]+' | '+p[3][:80]
            if any('B' in x[3][:1] for x in(h,p)): note+=' !!! '+h[3][:200]+p[3][:200]
            row.append(f'{f(h):28} {f(p):34}{note}')
        if '--short' not in sys.argv or any((R[k,n,'heap'][:2]==(0,0),)*1+(0,) != (R[k,n,'ptr'][:2]==(0,0),0) or sum(R[k,n,x][0]==0 for x in('heap','ptr'))!=sum(R[k,n,x][1]==0 for x in('heap','ptr')) for k in K) or 'DIFF' in ''.join(row) or '!!!' in ''.join(row): print(f'{n:22}',' || '.join(row))
    for k in K:
        c=collections.Counter(); 
        for n,_,_ in F:
            h,p=(R[k,n,x][:2]==(0,0) for x in('heap','ptr')); c[('BAD ' if n in BAD else '')+f'heap {"yes" if h else "no"} ptr {"yes" if p else "no"}']+=1
            c['check only']+=sum((R[k,n,x][0]==0)!=(R[k,n,x][1]==0) for x in('heap','ptr'))
        print(k,dict(c))
