"""longnative.py COMPILER [SEED,SEED...]: the good programs of long.py that COMPILER accepts, run as C (gcc -O2, ASan and UBSan) and in the interpreter:
the same result, record and arrays for 60 random inputs each, for every kind of event."""
import sys,subprocess,tempfile,pathlib,random,re,collections
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent)); import long; pank=long.pank; C=pank.Cell
def go(t):
    k=len(re.findall(r'\bK\d+\(usize\)',t.split('\n')[0])); e='Event::K0(x)'
    for i in range(1,k): e=f'if (kind == usize({i})) {{ Event::K{i}(x) }} else {{ {e} }}'
    return k,f'''export(c) fn go(kind: usize, x: usize, nonnull s: span<read,u8>, nonnull w: span<write,u8>, nonnull t: span<write,usize>, used: usize, errors: usize, width: usize, n: usize) -> usize {{
    let rec = Record {{ used: used, errors: errors, width: width, last: u8(0) }};
    let e = {e};
    let v = loan_write(rec) {{ |r| long(e, s, w, t, r, n) }};
    {{ v % usize(100000) }} + {{ rec@used % usize(100) + {{ rec@errors % usize(100) }} * usize(100) + {{ rec@width % usize(100) }} * usize(10000) + usize(rec@last) * usize(1000000) }} * usize(100000)
}}
'''
def one(j):
    c,topic,lines,seed=j; t=long.build(topic,lines,seed)['good']; k,g=go(t); t+=g; r=random.Random(seed); near=[int(x) for x in re.findall(r'\bu8\((\d+)\)',t[t.index('fn long'):])] or [0]
    us=lambda: r.choice((0,0,1,2,3,4,5,6,9,30,2**64-1)); ar=lambda m,f:[f() for _ in range(r.choice((1,2,3,4,5,8,m)))]; by=lambda: r.choice(near) if r.random()<.6 else r.choice((0,1,2,48,50,99,120,255))
    with tempfile.TemporaryDirectory() as d:
        d=pathlib.Path(d); (d/'a.nl').write_text(t); q=subprocess.run([c,'--emit-c-library',str(d/'lib'),str(d/'a.nl')],capture_output=True,text=True)
        if q.returncode: return topic,lines,seed,'refused',q.stderr[-200:]
        I=[(i%k,us(),ar(20,by),ar(12,by),ar(9,lambda: r.choice((0,1,2,5,900))),us(),us(),us(),us()) for i in range(60)]; want=[]; p=pank.Program(t)
        for ki,x,s,w,tt,u,e,wi,n in I:
            h=lambda ty,v: pank.Heap(ty,[C((ty,z)) for z in v]); a,b,z=h('u8',s),h('u8',w),h('usize',tt); p.steps=0; p.heaps=[]
            v=p.run(0,'go',[('usize',ki),('usize',x),pank.Span('read','u8',a.c,0,len(a.c),a),pank.Span('write','u8',b.c,0,len(b.c),b),pank.Span('write','usize',z.c,0,len(z.c),z),*[('usize',y) for y in(u,e,wi,n)]])
            want.append(' '.join(map(str,[v[1],*[m.v[1] for m in b.c],*[m.v[1] for m in z.c]])))
        m='#include <stdio.h>\n#include <stdint.h>\n#include <stddef.h>\n#include "lib.h"\nint main(void){\n'
        L=lambda v: '{'+','.join(f'{y}u' if y<2**32 else f'{y}ull' for y in v)+'}'; U=lambda y: f'(size_t){y}ull'
        for ki,x,s,w,tt,u,e,wi,n in I: m+=f'{{ uint8_t s[]={L(s)}; uint8_t w[]={L(w)}; size_t t[]={L(tt)}; printf("%zu",(size_t)go({U(ki)},{U(x)},s,{len(s)},w,{len(w)},t,{len(tt)},{U(u)},{U(e)},{U(wi)},{U(n)})); for(int i=0;i<{len(w)};i++)printf(" %u",w[i]); for(int i=0;i<{len(tt)};i++)printf(" %zu",t[i]); puts(""); }}\n'
        (d/'m.c').write_text(m+'}\n')
        for o in(['-O2'],['-O1','-g','-fsanitize=address,undefined','-fno-sanitize-recover=all']):
            b=subprocess.run(['gcc','-std=c17',*o,'-I.','m.c','lib.c','-o','x'],cwd=d,capture_output=True,text=True)
            if b.returncode: return topic,lines,seed,'cc',b.stderr[:600]
            q=subprocess.run(['./x'],cwd=d,capture_output=True,text=True)
            if q.returncode or q.stdout.split('\n')[:-1]!=want: return topic,lines,seed,'WRONG',(o[0],q.returncode,q.stderr[:300],[z for z in zip(q.stdout.split('\n'),want) if z[0]!=z[1]][:2])
    return topic,lines,seed,'right',len(set(want))
if __name__=='__main__':
    S=[int(x) for x in(sys.argv[2] if len(sys.argv)>2 else '1,2,3').split(',')]
    with ProcessPoolExecutor(4) as ex: R=list(ex.map(one,[(sys.argv[1],t,l,s) for t in long.TOPICS for l in long.SIZES for s in S]))
    print(collections.Counter((x[0],x[3]) for x in R)); print([x for x in R if x[3]!='right'][:4]); print('different outcomes in one program, least:',min([x[4] for x in R if x[3]=='right'] or [0]))
