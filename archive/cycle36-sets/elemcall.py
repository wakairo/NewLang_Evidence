#!/usr/bin/env python3
"""elemcall.py NEW [OLD...] -- a ref to an element of a fixed Array is given to a function that gives back a number, unit, bool, an Option, a struct or a sum (row 35, #2596).
Axes: what comes back x what else is given (nothing, another element, the SAME element, an index, the span of all) x read or write x what is believed afterwards (nothing, the element, its neighbour, the result). Right and wrong come from a model of the program.
Two refs to one element may live side by side (section 27: parameters are not taken to be disjoint), so the function may also give back what it reads through the second ref after the write. A wrong one: an index (3 cells) that can be out of range after the call. Accepted right ones run under ASan and the value is compared."""
import collections,itertools,os,re,subprocess,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
TOP='struct Two { a: u8, b: u8 }\nsum Say { Num(u8), No }\n'
RET={'u8':('u8','V','g'),'bool':('bool','V == u8(1)','if (g) { u8(1) } else { u8(0) }'),'unit':('unit','unit','u8(0)'),'Option':('Option<u8>','Option<u8>::Some(V)','match g { Some(v) => { v }, None => { u8(0) }, }'),
 'struct':('Two','Two { a: V, b: u8(0) }','g.a'),'sum':('Say','Say::Num(V)','match g { Num(v) => { v }, No => { u8(0) }, }')}
GET={'struct':'{ let Two { a, b } = g; a }'}
def programs():
    for ret,more,rw,bel,idx,big in itertools.product(RET,('nothing','another element','the same element','an index','the span of all','the same by a number'),('read','write','replace'),('nothing','the element','its neighbour','the result'),('constant','a number'),(0,1,2,3)):
        late=big>1; big%=2
        ty,mk,out=RET[ret]; out=GET.get(ret,out); new=9 if big else 2
        if late and (more not in('another element','the same element','the span of all','the same by a number') or ret=='unit'): continue
        if big and (rw=='read' or bel in('nothing',)): continue
        if bel=='the result' and ret in('unit','bool'): continue
        I='i' if idx=='a number' else 'usize(0)'
        R='read' if rw=='read' else 'write'; par=f'r: ref<{R},u8>'; act={'read':'let v = read(r); ','write':f'let v = read(r); store(r, u8({new})); ','replace':f'let v = replace(r, u8({new})); '}[rw]
        arg=f'element(array_span(q), {I})'; bad=None
        if more=='another element': par+=', o: ref<read,u8>'; arg+=', element(array_span(p), usize(2))'; act+='let w = read(o); '
        if more in('the same element','the same by a number'):
            if more=='the same by a number' and idx!='a number': continue
            par+=', o: ref<read,u8>'; arg+=f', element(array_span(p), {"i" if more=="the same element" and idx=="a number" else "usize(0)"})'; act+='let w = read(o); '
        if more=='an index': par+=', k: usize'; arg+=', usize(1)'; act+='let w = k; '
        if more=='the span of all': par+=', o: span<read,u8>'; arg+=', array_span(p)'; act+='let w = read(element(o, usize(1))); '
        two=more in('another element','the same element','the span of all','the same by a number')
        f=f'fn f({par}) -> {ty} {{ {act}{mk.replace("V","w" if late else "v")} }}\n'
        body='let t = Array<u8,3>{u8(1), u8(0), u8(2)}; '
        lend='loan_read' if rw=='read' else 'loan_write'
        call=f'{lend}(t) {{ |q| f({arg}) }}'
        if two: call=f'loan_read(t) {{ |p| {call} }}'
        body+=f'let g = {call}; '
        x={'nothing':None,'the element':'loan_read(t) { |z| read(element(array_span(z), usize(0))) }','its neighbour':'loan_read(t) { |z| read(element(array_span(z), usize(2))) }','the result':out}[bel]
        if x:
            body+=f'let x = {x}; let n = loan_read(t) {{ |z| read(element(array_span(z), usize(x))) }}; ';
        else: body+='let n = u8(0); '
        body+=f'let h = {out}; n * u8(10) + h' if ret!='unit' else 'n * u8(10)'
        def run(i):
            t=[1,0,2]; c=i if idx=='a number' else 0; old=t[c]; o={'another element':[2],'the same element':[i if idx=='a number' else 0],'the same by a number':[0],'the span of all':[0,1,2]}.get(more,[])
            if rw!='read':
                t[c]=new
            old=(t[1] if more=='the span of all' else t[o[0]]) if late else old
            res={'u8':old,'Option':old,'struct':old,'sum':old,'bool':int(old==1),'unit':0}[ret]; n=0
            if bel!='nothing':
                j={'the element':t[0],'its neighbour':t[2],'the result':res}[bel]
                if j>2: return 'out of range after the call'
                n=t[j]
            return n*10+res if ret!='unit' else n*10
        want=[run(i) for i in((0,2) if idx=='a number' else (0,0))]; mid=run(1); bad=next((w for w in [*want,mid] if isinstance(w,str)),None)
        text=TOP+f+f'fn in_(i: usize) -> u8 {{ if (i < usize(3)) {{ {body} }} else {{ u8(0) }} }}\nexport(c) fn go(c: bool) -> u8 {{ in_(if (c) {{ usize(2) }} else {{ usize(0) }}) }}\n'.replace('in_','work')
        yield f'{ret}/{more}/{rw}/{bel}/{idx}/{"big" if big else "small"}{"/late" if late else ""}',text,None if bad else want,bad
MAIN='#include <stdio.h>\n#include "l.h"\nint main(void){printf("%d %d\\n",(int)go(0),(int)go(1));return 0;}\n'
def one(x):
    n,t,want,bad=x
    with tempfile.TemporaryDirectory() as d:
        open(d+'/a.nl','w').write(t); o=[]
        for v in V: q=subprocess.run([v,'--check',d+'/a.nl'],capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',q.stderr); o.append('ok' if q.returncode==0 else m[1] if m else f'EXIT {q.returncode}')
        ran=''
        if o[0]=='ok' and not bad:
            open(d+'/m.c','w').write(MAIN); q=subprocess.run(f'{V[0]} --emit-c-library l a.nl && gcc -std=gnu17 -w -fsanitize=address,undefined -fno-sanitize-recover=all m.c l.c -o m && ./m',shell=True,cwd=d,capture_output=True,text=True); ran='ran' if q.stdout.split()==[str(w) for w in want] else f'DIFFERS {q.stdout} want {want} {q.stderr[:150]}'
    return n,bad,o,ran
if __name__=='__main__':
    P=[*programs()]
    if sys.argv[1]=='show': print(next(x[1] for x in P if x[0]==sys.argv[2])); sys.exit()
    V=[os.path.abspath(v) for v in sys.argv[1:]]; X=list(ThreadPoolExecutor(4).map(one,P)); print('programs',len(X),collections.Counter(x[1] or 'right' for x in X))
    for i,v in enumerate(V):
        A=[x for x in X if x[2][i]=='ok']; print(os.path.basename(v),'right accepted',collections.Counter(x[0].split('/')[0] for x in A if not x[1]),'| WRONG ACCEPTED',len(b:=[x[0] for x in A if x[1]]),b[:5])
        print('   right refused',collections.Counter((x[0].split('/')[0],x[2][i]) for x in X if not x[1] and x[2][i]!='ok').most_common(8)); print('   wrong refused',collections.Counter((x[1],x[2][i]) for x in X if x[1] and x[2][i]!='ok').most_common(6))
        if i: print('   LOST',[x[0] for x in X if x[2][i]=='ok' and x[2][0]!='ok'][:5])
    print('run',collections.Counter(x[3] for x in X).most_common(4))
