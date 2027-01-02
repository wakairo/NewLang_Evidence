#!/usr/bin/env python3
"""vouched.py NEW [OLD...] -- what is believed after `unchecked ref_from_ptr` (section 8.2, #2596). a (7) and c (3) live in one Domain, b (0) in another; q is one of the three, and the author vouches that it is not b.
The vouching is always true when the program runs, so every fault below is one of the compiler: it takes the number behind q for the number of a (or of c), or for a constant.
Axes: how q is picked x how the number is read through q x what is relied on x where (a function that gets the ptrs, or all in one) x q given as a value or through a link. Right ones ask the number that they use."""
import collections,itertools,os,re,subprocess,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
TOP='''struct Node { payload: u8, next: Option<ptr<Node>> }
struct Pair { x: u8, y: u8 }
fn value(n: ref<read,u8>) -> u8 { read(n) }
fn load(n: ref<read,Node>) -> u8 { read(n@payload) }
fn load2(n: ref<read,Node>) -> u8 { load(n) }
fn pair(n: ref<read,Node>) -> Pair { Pair { x: read(n@payload), y: u8(1) } }
fn less(n: ref<read,Node>) -> bool { read(n@payload) < u8(5) }
fn pick(a: ptr<Node>, c: ptr<Node>, b: ptr<Node>, k: u8) -> ptr<Node> { if (k == u8(0)) { a } else { if (k == u8(1)) { c } else { b } } }
fn peek(d: ref<read,LifetimeDomain>, q: ptr<Node>) -> u8 { let r = unchecked ref_from_ptr(read, q, d); read(r@payload) }
'''
PICK={'if':'let q = if (k == u8(0)) { a } else { if (k == u8(1)) { c } else { b } }; ','function':'let q = pick(a, c, b, k); ','two steps':'let q1 = if (k == u8(0)) { a } else { c }; let q = if (k < u8(2)) { q1 } else { b }; ',
 'loop':'let q = loop (i = u8(0), z = a) { if (i < k) { continue(i + u8(1), if (i == u8(0)) { c } else { b }); } else { break z; } }; '}
U='loan_read(d) { |s| let r = unchecked ref_from_ptr(read, q, s); %s }'; G='loan_read(d) { |s| let r = ref_from_ptr(read, %s, s); read(r@payload) }'
READ={'the field':U%'read(r@payload)','a function on the field':U%'value(r@payload)','a function on the node':U%'load(r)','two functions':U%'load2(r)','a struct comes back':'{ let Pair { x, y } = '+U%'pair(r)'+'; x }','a function that vouches':'loan_read(d) { |s| peek(s, q) }','a ref to the field':U%'{ let w = r@payload; read(w) }'}
TAB='{ let t = Array<u8,5>{u8(10), u8(11), u8(12), u8(13), u8(14)}; loan_read(t) { |z| read(element(array_span(z), usize(%s))) } }'
def rely(how,x):
    wr=lambda n,v:f'loan_read(d) {{ |s| let w = ref_from_ptr(write, {n}, s); store(w@payload, u8({v})) }}; '
    return {'itself, asked':(f'let x = {x}; if (x < u8(5)) {{ {TAB%"x"} }} else {{ u8(1) }}',1),'a, asked':(f'let x = {x}; let v = {G%"a"}; if (v < u8(5)) {{ {TAB%"v"} }} else {{ u8(1) }}',1),
     'a, x asked':(f'let x = {x}; if (x < u8(5)) {{ let v = {G%"a"}; {TAB%"v"} }} else {{ u8(1) }}',0),'a, read before':(f'let v = {G%"a"}; let x = {x}; if (x < u8(5)) {{ {TAB%"v"} }} else {{ u8(1) }}',0),
     'c, x asked':(f'let x = {x}; if (u8(5) < x) {{ let v = {G%"c"}; let n = u8(14) / {{ v - u8(3) }}; n }} else {{ u8(1) }}',0),'x, a asked':(f'let v = {G%"a"}; if (v == u8(4)) {{ let x = {x}; {TAB%"x"} }} else {{ let x = {x}; {TAB%"{ x + u8(2) }"} }}',0),
     'x, both written':(wr('a',2)+wr('c',1)+f'let x = {x}; {TAB%"x"}',0),'x, one written':(wr('a',2)+f'let x = {x}; {TAB%"{ x + u8(2) }"}',0),'the answer of less':('let g = '+U%'less(r)'+f'; if (g) {{ let v = {G%"a"}; {TAB%"v"} }} else {{ u8(1) }}',0)}[how]
RELY=['itself, asked','a, asked','a, x asked','a, read before','c, x asked','x, a asked','x, both written','x, one written','the answer of less']
def program(pick,rd,how,where):
    body,ok=rely(how,READ[rd]); body=PICK[pick]+body
    node=lambda n,v,d,undo:f'let g{n} = match try_allocate_one<Node>() {{ None => {{ {undo}return u8(99); }}, Some(g) => {{ g }}, }}; let OneBacking {{ allocation: m{n}, raw: w{n} }} = g{n}; let i{n} = into_slot<Node>(w{n}); let {n} = loan_read({d}) {{ |s| initialize(i{n}, Node {{ payload: u8({v}), next: Option<ptr<Node>>::None }}, s) }}; '
    end=lambda n,d:f'let u{n} = loan_exclusive_read({d}) {{ |t| destroy({n}, t) }}; deallocate(m{n}, erase_slot<Node>(u{n})); '
    fin='finalize_domain(d); finalize_domain(e); '; pre='let d = lifetime_domain(); let e = lifetime_domain(); '+node('a',7,'d',fin)+node('c',3,'d',end('a','d')+fin)+node('b',0,'e',end('c','d')+end('a','d')+fin)
    f=''
    if where=='function':
        b=body.replace('loan_read(d) { |s|','{').replace(', s)',', d)').replace('peek(s,','peek(d,'); f=f'fn f(a: ptr<Node>, c: ptr<Node>, b: ptr<Node>, d: ref<read,LifetimeDomain>, k: u8) -> u8 {{ {b} }}\n'; body='loan_read(d) { |s| f(a, c, b, s, k) }'
    return TOP+f+f'fn work(k: u8) -> u8 {{ {pre}let out = {{ {body} }}; {end("b","e")}{end("c","d")}{end("a","d")}{fin}out }}\nexport(c) fn go(k: u8) -> u8 {{ if (k < u8(2)) {{ work(k) }} else {{ u8(77) }} }}\n',ok
def want(how,k):
    x=[7,3][k]
    return (10+x if x<5 else 1) if how=='itself, asked' else 1
MAIN='#include <stdio.h>\n#include "l.h"\nint main(void){printf("%d %d\\n",(int)go(0),(int)go(1));return 0;}\n'
def one(p):
    t,ok=program(*p)
    with tempfile.TemporaryDirectory() as d:
        open(d+'/a.nl','w').write(t); o=[]
        for v in V: q=subprocess.run([v,'--check',d+'/a.nl'],capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',q.stderr); o.append('ok' if q.returncode==0 else m[1] if m else f'EXIT {q.returncode}')
        ran=''
        if o[0]=='ok':
            open(d+'/m.c','w').write(MAIN); q=subprocess.run(f'{V[0]} --emit-c-library l a.nl && gcc -std=gnu17 -w -fsanitize=address,undefined -fno-sanitize-recover=all m.c l.c -o m && ./m',shell=True,cwd=d,capture_output=True,text=True); ran='ran' if ok and q.stdout.split()==[str(want(p[2],k)) for k in(0,1)] else f'DIFFERS {q.stdout.strip()} {q.stderr[:120]}'
    return '/'.join(p),ok,o,ran
if __name__=='__main__':
    P=list(itertools.product(PICK,READ,RELY,('function','all in one')))
    if sys.argv[1]=='show': print(program(*sys.argv[2].split('/'))[0]); sys.exit()
    V=[os.path.abspath(v) for v in sys.argv[1:]]; X=list(ThreadPoolExecutor(4).map(one,P)); print('programs',len(X),'right',sum(x[1] for x in X))
    for i,v in enumerate(V):
        b=[x[0] for x in X if not x[1] and x[2][i]=='ok']; print(os.path.basename(v),'right accepted',sum(x[1] and x[2][i]=='ok' for x in X),'| WRONG ACCEPTED',len(b),b[:6])
        for s in(1,0): print('   ','right' if s else 'wrong','refused',collections.Counter((x[0].split('/')[2],x[2][i]) for x in X if x[1]==s and x[2][i]!='ok').most_common(10))
        if i: print('    LOST',[x[0] for x in X if x[1] and x[2][i]=='ok' and x[2][0]!='ok'][:5],'gained',sum(x[1] and x[2][i]!='ok' and x[2][0]=='ok' for x in X))
    print('run',collections.Counter(x[3] for x in X).most_common(5))
