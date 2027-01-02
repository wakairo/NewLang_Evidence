#!/usr/bin/env python3
"""meanings.py NEWLANGC ASSURANCE.py [--show NAME] -- pairs (before, after) in which only the meaning of a field changes (#2677). The function that reads the field is not touched, nor is anything below it.
Axes: where the field lives (6) x how the number comes there (13) x which function is edited (7) x who reads (3). Both versions are compiled and run for k = 0..4: when the number that the reader gives differs, the answer row of the reader
MUST NOT say that it continues or behaves the same (hard). When it does not differ (an edit that cannot reach it), 'unknown' is only a cost. The pinned proof of the reader must expire in the same cases."""
import collections,itertools,os,subprocess,sys,tempfile,json
from concurrent.futures import ThreadPoolExecutor
U,R='k % u8(5)','u8(4) - k % u8(5)'
# holder: types, make(n) expression, reader parameter type, expression of a ref to the field for a reader, how go lends x to call F
T='struct Text { n: u8, cap: u8 }\n'
H={'struct':(T,'Text { n: N, cap: u8(4) }','Text','t@n'),
 'struct in a struct':(T+'struct Outer { one: u8, inner: Text }\n','Outer { one: u8(1), inner: Text { n: N, cap: u8(4) } }','Outer','NEST'),
 'struct of one field':('struct Wrap { v: u8 }\n','Wrap { v: N }','Wrap','t@v'),
 'owner beside':('struct Buf { h: HeapArray<u8>, n: u8 }\n','OWN','Buf','t@n'),
 'variant':('sum Maybe { Has(u8), No }\n','Maybe::Has(N)','Maybe','SUM'),
 'variant with a struct':(T+'sum Maybe { Has(Text), No }\n','Maybe::Has(Text { n: N, cap: u8(4) })','Maybe','SUM2'),
}
def reader(h):
    ty,mk,P,r=H[h]
    if r=='NEST': return f'fn raw(t: ref<read,{P}>) -> u8 {{ let i = t@inner; read(i@n) }}\n'
    if r=='SUM': return f'fn raw(t: {P}) -> u8 {{ match t {{ Has(v) => {{ v }}, No => {{ u8(77) }}, }} }}\n'
    if r=='SUM2': return f'fn raw(t: {P}) -> u8 {{ match t {{ Has(v) => {{ let Text {{ n, cap }} = v; n }}, No => {{ u8(77) }}, }} }}\n'
    return f'fn raw(t: ref<read,{P}>) -> u8 {{ read({r}) }}\n'
BY={'raw':'','calls raw':'','compares':''}
def program(h,path,edit,who,new):
    ty,mk,P,r=H[h]; own=h=='owner beside'; summ=r.startswith('SUM'); E=R if new else U; pre=''; 
    if own: mk='Buf { h: a, n: N }'
    a='a: HeapArray<u8>, ' if own else ''; g='a, ' if own else ''
    # which function computes the number that changes meaning
    size=f'fn size(k: u8) -> u8 {{ {U} }}\n'
    if edit=='the caller': src=E
    elif edit=='a helper of numbers': pre+=f'fn size(k: u8) -> u8 {{ {E} }}\n'; src='size(k)'
    elif edit=='a helper of a helper': pre+=f'fn deep(k: u8) -> u8 {{ {E} }}\nfn size(k: u8) -> u8 {{ deep(k) }}\n'; src='size(k)'
    elif edit=='which helper': pre+=size+f'fn room(k: u8) -> u8 {{ {R} }}\n'; src='room(k)' if new else 'size(k)'
    elif edit=='a condition': src='if (k < u8(3)) { u8(1) } else { u8(2) }' if new else 'if (k < u8(2)) { u8(1) } else { u8(2) }'
    elif edit=='a constant': pre+=f'fn base() -> u8 {{ u8({2 if new else 3}) }}\n'; src='base()'
    elif edit=='nothing that reaches it': pre+=f'fn apart(y: u8) -> u8 {{ y / u8({2 if new else 3}) }}\n'; src=U
    M=lambda e:mk.replace('N',e)
    build=''
    if path=='in place': build=f'let n = {src}; let x = {M("n")}; '
    elif path=='maker': pre+=f'fn mk({a}n: u8) -> {P} {{ {M("n")} }}\n'; build=f'let x = mk({g}{src if "if" not in src else "{ "+src+" }"}); '
    elif path=='maker of a maker': pre+=f'fn mk({a}n: u8) -> {P} {{ {M("n")} }}\nfn mid({a}n: u8) -> {P} {{ mk({g}n) }}\n'; build=f'let n = {src}; let x = mid({g}n); '
    elif path=='the edited one is in the middle': pre+=f'fn mk({a}n: u8) -> {P} {{ {M("n")} }}\nfn mid({a}k: u8) -> {P} {{ let n = {src}; mk({g}n) }}\n'; build=f'let x = mid({g}k); '
    elif path=='request': pre+=f'struct Req {{ size: u8 }}\nfn mk({a}q: Req) -> {P} {{ let Req {{ size }} = q; let n = size; {M("n")} }}\nfn ask(k: u8) -> Req {{ let n = {src}; Req {{ size: n }} }}\n'; build=f'let q = ask(k); let x = mk({g}q); '
    elif path=='option': pre+=f'fn ask(k: u8) -> Option<u8> {{ let n = {src}; if (k < u8(200)) {{ Option<u8>::Some(n) }} else {{ Option<u8>::None }} }}\nfn mk({a}n: u8) -> {P} {{ {M("n")} }}\n'; build=f'let n = match ask(k) {{ Some(v) => {{ v }}, None => {{ u8(50) }}, }}; let x = mk({g}n); '
    elif path=='array': pre+=f'fn mk({a}q: ref<read,Array<u8,2>>) -> {P} {{ let n = read(element(array_span(q), usize(1))); {M("n")} }}\n'; build=f'let n = {src}; let b = Array<u8,2>{{u8(0), n}}; let x = loan_read(b) {{ |q| mk({g}q) }}; '
    elif path=='out parameter': pre+=f'fn put(w: ref<write,u8>, k: u8) -> unit {{ let n = {src}; store(w, n) }}\nfn mk({a}n: u8) -> {P} {{ {M("n")} }}\n'; build=f'let c = u8(0); loan_write(c) {{ |w| put(w, k) }}; let x = mk({g}c); '
    elif path=='loop': build=f'let n = {src}; let m = loop (i = u8(0), s = u8(0)) {{ if (i < n) {{ continue(i + u8(1), if (s < u8(9)) {{ s + u8(1) }} else {{ s }}); }} else {{ break s; }} }}; let x = {M("m")}; '
    elif path in('setter','setter of a setter'):
        if summ: return None
        pre+=f'fn set(t: ref<write,{P}>, v: u8) -> unit {{ {"let i = t@inner; store(i@n, v)" if r=="NEST" else f"store({r}, v)"} }}\n'; f='set'
        if path!='setter': pre+=f'fn by(t: ref<write,{P}>, v: u8) -> unit {{ set(t, v) }}\n'; f='by'
        build=f'let n = {src}; let x = {M("u8(0)")}; loan_write(x) {{ |w| {f}(w, n) }}; '
    elif path=='two entries':       # C carries the number from one entry to the other
        pre+=f'fn mk({a}n: u8) -> {P} {{ {M("n")} }}\nexport(c) fn first(k: u8) -> u8 {{ {src} }}\n'; build=f'let x = mk({g}k); '
    elif path=='kept by C': pre+=f'unchecked extern(c) fn keep(v: u8) -> unit;\nunchecked extern(c) fn given() -> u8;\nfn mk({a}n: u8) -> {P} {{ {M("n")} }}\nexport(c) fn first(k: u8) -> u8 {{ let n = {src}; keep(n); u8(0) }}\n'; build=f'let n = given(); let x = mk({g}n); '
    call=lambda f:f'{f}(x)' if summ else f'loan_read(x) {{ |r| {f}(r) }}'
    A=P if summ else f'ref<read,{P}>'
    rd=reader(h); f='raw'
    if who=='calls raw': rd+=f'fn twice(t: {A}) -> u8 {{ raw(t) % u8(100) }}\n'; f='twice'
    if who=='compares': rd=''.join(rd).replace('fn raw(','fn raw(')+f'fn full(t: {A}) -> bool {{ raw(t) == u8(2) }}\n'; f='full'
    end='let y = '+call(f)+'; '
    if who=='compares': end+='let z = if (y) { u8(1) } else { u8(0) }; '
    out='z' if who=='compares' else 'y'
    body=build+end+(f'let Buf {{ h, n: n9 }} = x; release_heap(h); ' if own else '')+out
    if own: body=f'match try_heap_array<u8>(usize(1)) {{ None => {{ u8(99) }}, Some(a) => {{ {body} }}, }}'
    return ty+rd+pre+f'export(c) fn go(k: u8) -> u8 {{ {body} }}\n',f
PATHS=['in place','maker','maker of a maker','the edited one is in the middle','request','option','array','out parameter','loop','setter','setter of a setter','two entries','kept by C']
EDITS=['the caller','a helper of numbers','a helper of a helper','which helper','a condition','a constant','nothing that reaches it']
def pairs():
    for h,p,e,w in itertools.product(H,PATHS,EDITS,BY):
        a=program(h,p,e,w,0)
        if a: yield '/'.join((h,p,e,w)),p,a[1],a[0],program(h,p,e,w,1)[0]
MAIN='#include <stdio.h>\n#include "l.h"\nstatic uint8_t kept; void keep(uint8_t v){kept=v;} uint8_t given(void){return kept;}\nint main(void){for(int k=0;k<5;k++){%s printf("%%d ",(int)go(%s));}return 0;}\n'
def one(x):
    n,p,f,b,a=x
    with tempfile.TemporaryDirectory() as d:
        for v,t in(('b',b),('a',a)): open(f'{d}/{v}.nl','w').write(t)
        out=[]; open(d+'/l0.h','w').write('#include <stdint.h>\nvoid keep(uint8_t v);\nuint8_t given(void);\n')
        for v in 'ba':
            os.mkdir(d+'/'+v); q=subprocess.run([K,'--emit-c-library','l','../'+v+'.nl',*(['--c-header','../l0.h'] if p=='kept by C' else [])],cwd=d+'/'+v,capture_output=True,text=True)
            if q.returncode: return n,'REFUSED '+q.stderr[:160],0,0
            open(f'{d}/{v}/m.c','w').write(MAIN%(('first(k);' if p=='kept by C' else ''),'first(k)' if p=='two entries' else 'k')); q=subprocess.run('gcc -std=gnu17 -O0 -w *.c -o m && ./m',shell=True,cwd=d+'/'+v,capture_output=True,text=True)
            if q.returncode: return n,'NO RUN '+q.stderr[:160],0,0
            out.append(q.stdout)
        run=lambda *a:subprocess.run([sys.executable,TOOL,*a],cwd=d,capture_output=True,text=True)
        r=run('record',K,'b.nl'); open(d+'/old.json','w').write(r.stdout); open(d+'/proof.txt','w').write('by hand')
        q=run('pin','old.json',f,'answer','--proof','proof.txt'); open(d+'/p.json','w').write('['+q.stdout+']' if q.stdout else '[]')
        r=run('diff','old.json',K,'a.nl','--json','--proofs','p.json')
        if r.returncode: return n,'TOOL '+r.stderr[-200:],0,0
        J=json.loads(r.stdout); A=[y['after'] for y in J['rows']+J['lost'] if y['function']==f and y['guarantee']=='answer']
        return n,'hard' if out[0]!=out[1] else 'soft',A[0] if len(A)==1 else f'ROWS {A}',(J.get('proofs') or [dict(after='NO PIN '+q.stderr[-80:])])[0]['after']
if __name__=='__main__':
    X=[*pairs()]
    if '--show' in sys.argv: print(*next((b,'-----\n'+a) for n,_,_,b,a in X if n==sys.argv[-1]),sep='\n'); sys.exit()
    K,TOOL=map(os.path.abspath,sys.argv[1:3]); Y=list(ThreadPoolExecutor(4).map(one,X if len(sys.argv)<4 else X[::int(sys.argv[3])]))
    print('pairs',len(Y),collections.Counter(y[1][:90] for y in Y).most_common(8)); OK=('unknown','expired','recheck','re-check','changed','lost')
    for t in('hard','soft'):
        print(t,'answer',collections.Counter(y[2] for y in Y if y[1]==t),'proof',collections.Counter(y[3] for y in Y if y[1]==t))
    for i,w in((2,'answer'),(3,'proof')):
        b=[y for y in Y if y[1]=='hard' and y[i] in('same behaviour','continues','moved')]; print('MISSED by the',w,len(b),[y[0] for y in b][:12])
        for j,ax in enumerate(('holder','path','edit','reader')): b and print('   ',ax,dict(collections.Counter(y[0].split('/')[j] for y in b)))
    print('soft unknown by edit',collections.Counter(y[0].split('/')[2] for y in Y if y[1]=='soft' and y[2]=='unknown').most_common(8)); print('not counted',[(y[0],y[1]) for y in Y if y[1] not in('hard','soft')][:3])
