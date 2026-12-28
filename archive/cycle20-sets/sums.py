"""sums.py COMPILER [--base COMPILER] [--seeds 1,2] [--sizes 2,16,17,64] [--keep DIR]: sums of 2 to 64 kinds (#2567, cycle 20).
Each case is a good program and the same program with one fault in one arm:
 drop    one arm is taken out              twice   one arm is written twice            other   an arm for a kind that the sum does not have
 bounds  an arm loses the test before an index     zero    an arm loses the test before a division
 leak    an arm keeps the heap array of its kind   again   an arm releases it twice    type    an arm uses its value as a value of another type
Shapes: plain (a match in a function), owner (some kinds hold a heap array), ref (the match is on a ref to the sum), array (on an element of an array),
machine (a loop whose state is the sum, with a second match for the next state), inner (a kind holds a second sum with as many kinds).
Truth: every fault can happen by construction, because the payload is an argument from C. The good ones are run as C (gcc -O2; ASan, UBSan and leaks)
for every kind and several payloads, and compared with the result that this file computes. 65 kinds must be refused, not crash."""
import sys,random,re,subprocess,tempfile,pathlib,collections,time
from concurrent.futures import ThreadPoolExecutor
SHAPES=['plain','owner','ref','array','machine','inner']; X=[0,1,3,4,5,7,200,255,256,2**64-1]; S=[11,22,33,44,55]
DECL={'none':'','u8':'(u8)','index':'(usize)','div':'(usize)','pair':'(Pair)','heap':'(HeapArray<u8>)','inner':'(Inner)'}
MAKE={'none':'','u8':'(u8(x % usize(256)))','index':'(x)','div':'(x)','pair':'(Pair { at: x, tag: u8(x % usize(256)) })','inner':'(inner(x))'}
def arm(k,c,fault=None):
    g=fault not in('bounds','zero')
    if k=='none': return f'usize({c})',lambda x:c
    if k=='u8': return (f'usize({c}) + v' if fault=='type' else f'usize({c}) + usize(v)'),lambda x:c+x%256
    if k=='index': return (f'if (v < len(s)) {{ usize({c}) + usize(read(element(s, v))) }} else {{ usize({c}) }}' if g else f'usize({c}) + usize(read(element(s, v)))'),lambda x:c+(S[x] if x<len(S) else 0)
    if k=='div': return (f'if (v == usize(0)) {{ usize({c}) }} else {{ usize({c}) + usize(1000) / v }}' if g else f'usize({c}) + usize(1000) / v'),lambda x:c+(1000//x if x else 0)
    if k=='pair': return (f'if (v@at < len(s)) {{ usize({c}) + usize(v@tag) }} else {{ usize({c}) }}' if g else f'usize({c}) + usize(read(element(s, v@at)))'),lambda x:c+(x%256 if x<len(S) else 0)
    if k=='inner': return f'usize({c}) + inner_value(v)',None
    n='{ let n = loan_read(v) { |r| len(array_span(r)) }; '; m=f'usize({c}) + n % usize(1000) }}'
    return n+{'leak':'','again':'release_heap(v); release_heap(v); '}.get(fault,'release_heap(v); ')+m,lambda x:c+x%7+1
def build(shape,n,seed):
    """{fault: (text, line of the fault)}, expected(k,x)"""
    r=random.Random(f'{shape}{n}/{seed}'); copy=['none','none','u8','index','div','pair']; kinds=[r.choice(copy+(['heap']*3 if shape=='owner' else ['inner'] if shape=='inner' else [])) for _ in range(n)]
    must={'owner':['heap','index'],'inner':['inner','index']}.get(shape,['u8','index','div'])[:n]
    for i,k in zip(r.sample(range(n),len(must)),must): kinds[i]=k
    C=[1000*i+r.randrange(900) for i in range(1,n+1)]; order=list(range(n)); r.random()<.5 and r.shuffle(order); N=[('K%d'%i) for i in range(n)]; nxt=[r.randrange(n) for _ in N]
    A={i:arm(kinds[i],C[i]) for i in order}; I=r.randrange(1000)
    def text(fault,at=None):
        L=[f'sum E {{ {" ".join(N[i]+DECL[kinds[i]]+"," for i in range(n))} }}','struct Pair { at: usize, tag: u8 }','']
        if shape=='inner':
            L+=[f'sum Inner {{ {" ".join(f"J{i}(usize)," if i%3 else f"J{i}," for i in range(n))} }}','fn inner(x: usize) -> Inner {',*[f'    if (x == usize({i})) {{ return Inner::J{i}{"(x)" if i%3 else ""}; }} else {{ unit }};' for i in range(1,n)],'    Inner::J0','}',
                'fn inner_value(e: Inner) -> usize {','    match e {',*[f'        J{i}(v) => {{ usize({I}) + v % usize(50) }},' if i%3 else f'        J{i} => {{ usize({I+i}) }},' for i in range(n)],'    }','}']
        L+=['fn make(k: usize, x: usize) -> E {']
        for i in range(1,n):
            if kinds[i]=='heap': L+=[f'    if (k == usize({i})) {{',f'        match try_heap_array<u8>(x % usize(7) + usize(1)) {{ Some(h) => {{ return E::{N[i]}(h); }}, None => {{ return make_other(); }}, }}','    } else { unit };']
            else: L+=[f'    if (k == usize({i})) {{ return E::{N[i]}{MAKE[kinds[i]]}; }} else {{ unit }};']
        L+=[f'    E::{N[0]}{MAKE[kinds[0]]}' if kinds[0]!='heap' else f'    match try_heap_array<u8>(x % usize(7) + usize(1)) {{ Some(h) => {{ E::{N[0]}(h) }}, None => {{ make_other() }}, }}','}']
        if 'heap' in kinds: j=[i for i in range(n) if kinds[i]!='heap'][0]; L.insert(3,'fn make_other() -> E { let x = usize(0); E::%s%s }'%(N[j],MAKE[kinds[j]]))
        line=0; ind='    '
        def arms(wrap):
            nonlocal line
            for i in order:
                b=arm(kinds[i],C[i],fault if i==at else None)[0]
                if i==at: line=len(L)+1
                if fault=='drop' and i==at: line=head; continue
                p=f'{N[i]}(v)' if kinds[i]!='none' else N[i]; L.append(f'{ind}        {p} => {{ {wrap(i,b)} }},')
                if fault=='twice' and i==at: L.append(L[-1]); line=len(L)
                if fault=='other' and i==at: L.append(f'{ind}        Extra => {{ {wrap(i,"usize(1)")} }},'); line=len(L)
        if shape=='machine':
            L+=['fn value(first: E, s: span<read,u8>, x: usize) -> usize {','    loop (e = first, sum = usize(0), left = usize(9)) {','        if (left == usize(0) || sum > usize(1000000)) { break sum; } else { unit };']; head=len(L)+1; L+=['        let add = match e {']; ind='    '
            arms(lambda i,b:b); L+=['        };','        let next = match e {',*[f'            {N[i]}{"(v)" if kinds[i]!="none" else ""} => {{ make(usize({nxt[i]}), x) }},' for i in order],'        };','        if (add > usize(100000)) { break sum; } else { unit };','        continue(next, sum + add, left - usize(1));','    }','}']
        else:
            a,m={'ref':('e: ref<read,E>','e'),'array':('e: E, other: E','m')}.get(shape,('e: E','e'))
            L+=[f'fn value({a}, s: span<read,u8>) -> usize {{']
            if shape=='array': L+=['    let a = Array<E,3>{other, e, other};','    let m = loan_read(a) { |r| read(element(array_span(r), usize(1))) };']
            head=len(L)+1; ind=''; L+=[f'    match {m} {{']; arms((lambda i,b: 'let p = read(v); '+re.sub(r'\bv\b','p',b) if kinds[i]!='none' else b) if shape=='ref' else lambda i,b:b); L+=['    }','}']
        L+=['export(c) fn go(k: usize, x: usize, nonnull s: span<read,u8>) -> usize {']+{'ref':['    let e = make(k, x);','    loan_read(e) { |r| value(r, s) }'],'array':['    value(make(k, x), make(usize(0), x), s)'],'machine':['    value(make(k, x), s, x)']}.get(shape,['    value(make(k, x), s)'])+['}']
        return '\n'.join(L)+'\n',line
    T={'good':text(None)}; pick=lambda ks: r.choice([i for i in range(n) if kinds[i] in ks])
    for f in('drop','twice','other'): T[f]=text(f,r.randrange(n))
    for f,ks in(('bounds',('index','pair')),('zero',('div',)),('leak',('heap',)),('again',('heap',)),('type',('u8',))):
        if set(ks)&set(kinds): T[f]=text(f,pick(ks))
    def one(k,x):
        if kinds[k]=='inner': j=x if 1<=x<n else 0; return C[k]+I+(x%50 if j%3 else j)
        return A[k][1](x)
    def want(k,x):
        if shape!='machine': return one(k,x)
        t=0
        for _ in range(9):
            if t>1000000: break
            t+=one(k,x); k=nxt[k]
        return t
    return T,want
def check(c,p):
    t=time.time(); q=subprocess.run([c,'--check',str(p)],capture_output=True,text=True); m=re.search(r':(\d+):[\d:-]+: error\(\w+\)\[([A-Z0-9-]+)\]',q.stderr)
    return (('ok',0) if not q.returncode else (m[2],int(m[1])) if m and q.returncode==3 else (f'CRASH{q.returncode}'+q.stderr[:200],0)),time.time()-t
def native(c,p,n,want):
    with tempfile.TemporaryDirectory() as d:
        q=subprocess.run([c,'--emit-c-library','lib',str(p)],cwd=d,capture_output=True,text=True)
        if q.returncode: return 'EMIT '+q.stderr[:200]
        J=[(k,x) for k in range(n) for x in X]; (pathlib.Path(d)/'m.c').write_text('#include <stdio.h>\n#include <stdint.h>\n#include <stddef.h>\n#include "lib.h"\nint main(void){ static const uint8_t s[]={%s}; static const unsigned long long x[]={%s}; for(size_t k=0;k<%d;k++)for(size_t i=0;i<%d;i++)printf("%%zu\\n",(size_t)go(k,(size_t)x[i],s,%d)); }\n'%(','.join(map(str,S)),','.join(f'{x}ull' for x in X),n,len(X),len(S)))
        for o in(['-O2'],['-O1','-g','-fsanitize=address,undefined','-fno-sanitize-recover=all']):
            b=subprocess.run(['gcc','-std=c17',*o,'-I.','m.c','lib.c','-o','x'],cwd=d,capture_output=True,text=True)
            if b.returncode: return 'CC '+b.stderr[:300]
            q=subprocess.run(['./x'],cwd=d,capture_output=True,text=True); w=[want(k,x) for k,x in J]; g=[int(z) for z in q.stdout.split()]
            if q.returncode or g!=w: return f'WRONG exit {q.returncode} {q.stderr[:200]} {[(j,a,b) for j,a,b in zip(J,g,w) if a!=b][:3]}'
    return 'right'
def main():
    A=sys.argv[1:]; opt=lambda k,d=None: A[A.index(k)+1] if k in A else d; c,base=A[0],opt('--base'); Z=[int(x) for x in opt('--sizes','2,5,15,16,17,18,31,32,33,40,48,63,64,65').split(',')]; seeds=opt('--seeds','1,2').split(',')
    tmp=tempfile.TemporaryDirectory(); D=pathlib.Path(opt('--keep',tmp.name)); D.mkdir(parents=True,exist_ok=True)
    def go(j):
        shape,n,s=j; T,want=build(shape,n,s); O={}
        for f,(t,line) in T.items(): p=D/f'{shape}-{n}-{s}-{f}.nl'; p.write_text(t); O[f]=(*check(c,p),line,check(base,p)[0][0] if base else None)
        return j,O,native(c,D/f'{shape}-{n}-{s}-good.nl',n,want) if O['good'][0][0]=='ok' else None
    with ThreadPoolExecutor(4) as ex: R=list(ex.map(go,[(h,n,s) for n in reversed(Z) for h in SHAPES for s in seeds]))
    print('kinds  good accepted, base, native right   faults refused, at the fault   FALSE  slowest s  codes of refused good')
    for n in Z:
        Q=[r for r in R if r[0][1]==n]; g=[r[1]['good'] for r in Q]; b=[(f,o) for r in Q for f,o in r[1].items() if f!='good']
        print(f"{n:5}  {sum(o[0][0]=='ok' for o in g)}/{len(g)}, {sum(o[3]=='ok' for o in g) if base else '-'}, {sum(r[2]=='right' for r in Q)}   {sum(o[0][0]!='ok' for _,o in b)}/{len(b)}, {sum(o[0][1]==o[2] for _,o in b)}   {sum(o[0][0]=='ok' for _,o in b)}  {max(o[1] for r in Q for o in r[1].values()):.2f}  {dict(collections.Counter(o[0][0] for o in g if o[0][0]!='ok'))}")
    H=collections.defaultdict(collections.Counter)
    for j,O,_ in R:
        for f,o in O.items():
            if j[1]<65: H[f][o[0][0]+('' if f=='good' or o[0][1]==o[2] else ' (another line)')]+=1
    for f in H: print(f'{f:7}',dict(H[f]))
    print('FALSE',[(j,f) for j,O,_ in R for f,o in O.items() if f!='good' and o[0][0]=='ok'][:10]); print('NATIVE NOT RIGHT',[(j,x) for j,_,x in R if x and x!='right'][:5]); print('LOST',[(j,f) for j,O,_ in R for f,o in O.items() if o[3]=='ok' and o[0][0]!='ok'][:10]); print('CRASH',[(j,f,o[0][0]) for j,O,_ in R for f,o in O.items() if 'CRASH' in o[0][0]][:5])
if __name__=='__main__': main()
