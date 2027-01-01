"""late.py COMPILER [OLD] [--run]: facts that stop being true only after several turns (#2670, PR 2672). K+1 things stand in a row; each step moves every one a place forward, so the bad one comes to the front after K steps.
  fact   len: the length of a HeapArray (plain, in a struct, through a function with a ref)  range: a number below 8  rel: a number not above n  ptr: whose domain a ptr belongs to  kind: which variant a sum has
         pair, pair-struct, flag, same, one: what stood there before the loop (lo <= hi of two places or of a struct; a bool that stands for p <= q; the number p itself, below 8 or not above q)
  merge  loop | params (a loop that carries the row itself) | nested (the steps in an inner loop) | if | match (K steps, each in an arm);  K 1 to 8
  wrong  the last one breaks the use at the front;  right: it does not. --check, and C as a library; --run builds what is accepted and runs it (ASan, UBSan, every allocation failing in turn)."""
import sys,re,os,pathlib,subprocess,tempfile,collections,itertools,hashlib
from concurrent.futures import ThreadPoolExecutor
HEAD='''struct Page { no: u8 }
struct Box { d: HeapArray<u8>, k: u8 }
struct Pair { lo: u8, hi: u8 }
sum Kind { Empty, Full(usize), }
sum Side { Left, Right, }
fn put(w: ref<write,Box>, e: HeapArray<u8>) -> HeapArray<u8> { replace(w@d, e) }
'''
def row(f,bad,K):
    """statements that make the row, one step, the use (a value u8), the text around"""
    if f[:3]=='len':
        how=f[4:]; box=how!='plain'; L=[8]*K+[1 if bad else 4]; pre=''; post=''; frees=''
        for i,n in enumerate(L):
            free=''.join(f'release_heap(h{j}); ' for j in range(i)); pre+=f'match try_heap_array<u8>(usize({n})) {{ None => {{ {free}u8(0) }}, Some(h{i}) => {{\n'; post+=' }, }'
        if box: pre+=''.join(f'let b{i} = Box {{ d: h{i}, k: u8(0) }}; ' for i in range(K+1)); end=''.join(f'let Box {{ d: d{i}, k: k{i} }} = b{i}; release_heap(d{i}); ' for i in range(K+1))
        else: end=''.join(f'release_heap(h{i}); ' for i in range(K+1))
        ex=lambda i,e,o: f'let {o} = loan_write({"b" if box else "h"}{i}) {{ |w| '+('put(w, %s)'%e if how=='fn' else 'replace(w@d, %s)'%e if how=='struct' else 'replace(w, %s)'%e)+' }; '
        st='match try_heap_array<u8>(usize(0)) { None => { unit }, Some(e0) => { '+ex(K,'e0','x%d'%K)+''.join(ex(i,f'x{i+1}',f'x{i}') for i in range(K-1,-1,-1))+ex(K,'x0','e1')+'release_heap(e1) }, };'
        use=f'loan_read({"b0" if box else "h0"}) {{ |r| let s = array_span(r{"@d" if box else ""}); read(element(s, usize(3))) }}'
        return pre,st,use,end,post
    if f=='ptr':
        al=lambda i,l,z:f'match try_allocate_one<Page>() {{ None => {{ {z}u8(0) }}, Some(g{i}) => {{ let OneBacking {{ allocation: m{i}, raw: w{i} }} = g{i}; let q{i} = into_slot<Page>(w{i}); let a{i} = loan_read({l}) {{ |s| initialize(q{i}, Page {{ no: u8({i+1}) }}, s) }};\n'
        fr=lambda i,l:f'let e{i} = loan_exclusive_read({l}) {{ |x1| destroy(a{i}, x1) }}; let r{i} = erase_slot<Page>(e{i}); deallocate(m{i}, r{i}); '
        l1='lb' if bad else 'la'; fin='finalize_domain(la); finalize_domain(lb); '
        pre='let la = lifetime_domain(); let lb = lifetime_domain();\n'+al(0,'la',fin)+al(1,l1,fr(0,'la')+fin); V=['a0']*K+['a1']; use='loan_read(la) { |s| let w = ref_from_ptr(read, x0, s); read(w@no) }'; end=fr(1,l1)+fr(0,'la')+fin; post=' }, } }, }'
    elif f in('pair','pair-struct','flag','same','one'):   # what stood in a place before the loop is known only as the same p and q
        end=post=''; t8='let t8 = Array<u8,8> { u8(1), u8(2), u8(3), u8(4), u8(5), u8(6), u8(7), u8(8) };\n'; pre=t8+('if (p <= q) { unit } else { return u8(0); };\n' if f[:4]=='pair' or f=='one' else 'if (p < u8(8)) { unit } else { return u8(0); };\n' if f=='same' else '')
        if f=='pair':
            V=None; names=['l','h']; pre+=''.join(f'let l{i} = {"q" if bad and i==K else "p"}; let h{i} = {"p" if bad and i==K else "q"}; ' for i in range(K+1))+'\n'
            st=' '.join(f'let t{v}{i} = {v}{i+1}; loan_write({v}{i}) {{ |w| store(w, t{v}{i}) }};' for i in range(K) for v in 'lh'); return pre,st,'h0 - l0',end,post
        V={'pair-struct':['Pair { lo: p, hi: q }']*K+['Pair { lo: q, hi: p }' if bad else 'Pair { lo: p, hi: q }'],'flag':['f0']*K+['true' if bad else 'f0'],'same':['p']*K+['q' if bad else 'p'],'one':['p']*K+['u8(255)' if bad else 'p']}[f]
        if f=='flag': pre+='let f0 = p <= q;\n'
        use={'pair-struct':'x0@hi - x0@lo','flag':'if (x0) { q - p } else { u8(0) }','one':'q - x0','same':'loan_read(t8) { |r| read(element(array_span(r), usize(x0))) }'}[f]
    else:
        pre='let t8 = Array<u8,8> { u8(1), u8(2), u8(3), u8(4), u8(5), u8(6), u8(7), u8(8) };\n'; end=post=''; at='loan_read(t8) { |r| read(element(array_span(r), %s)) }'
        if f=='range': V=['usize(1)']*K+['usize(8)' if bad else 'usize(7)']; use=at%'x0'
        if f=='rel': V=['usize(0)']*K+['top' if bad else 'n']; pre+='let top = if (n < usize(100)) { n + usize(1) } else { usize(1) };\n' if bad else ''; use='{ let gap = n - x0; if (gap < usize(8)) { '+at%'gap'+' } else { u8(0) } }'
        if f=='kind': V=['Kind::Empty']*K+['Kind::Full(usize(8))' if bad else 'Kind::Full(usize(7))']; use='match x0 { Empty => { u8(1) }, Full(v) => { '+at%'v'+' }, }'
    return V,pre,use,end,post
def make(f,m,K,bad):
    r=row(f,bad,K); T={'range':'usize','rel':'usize','ptr':'ptr<Page>','kind':'Kind','pair-struct':'Pair','flag':'bool','same':'u8','one':'u8'}
    if f[:3]=='len' or f=='pair':
        if m=='params': return None
        pre,st,use,end,post=r
    else:
        V,pre,use,end,post=r
        if m!='params': pre+=''.join(f'let x{i} = {v}; ' for i,v in enumerate(V))+'\n'; st=' '.join(f'loan_write(x{i}) {{ |w| store(w, x{i+1}) }};' for i in range(K))
    last='if (sum > usize(200)) { u8(200) } else { u8(1) }'
    if m=='params':
        names=[f'x{i}' for i in range(K+1)]; core=f'let y = loop (i = usize(0), acc = u8(0), '+', '.join(f'{a} = {v}' for a,v in zip(names,V))+f') {{ if (i >= n) {{ break acc; }} else {{ unit }}; let u = {use}; continue(i + usize(1), u, '+', '.join(names[1:]+names[-1:])+'); };'
    elif m in('loop','nested'):
        s=st if m=='loop' else f'loop (j = usize(0)) {{ if (j >= usize(1)) {{ break unit; }} else {{ unit }}; {st} continue(j + usize(1)); }};'
        core=f'let y = loop (i = usize(0), acc = u8(0)) {{ if (i >= n) {{ break acc; }} else {{ unit }}; let u = {use};\n    {s}\n    continue(i + usize(1), u); }};'
    else: core='let side = if (c) { Side::Left } else { Side::Right };\n'+''.join(f'if (c) {{ {st} }} else {{ unit }};\n' if m=='if' else f'match side {{ Left => {{ {st} }}, Right => {{ unit }}, }};\n' for _ in range(K))+f'let y = {use};'
    return HEAD+f'export(c) fn go(c: bool, n: usize, p: u8, q: u8) -> u8 {{ {pre}{core}\n{end}y{post} }}\n'
FACT=('len-plain','len-struct','len-fn','range','rel','ptr','kind','pair','pair-struct','flag','same','one'); MERGE=('loop','params','nested','if','match')
def every():
    for f,m,K,b in itertools.product(FACT,MERGE,range(1,9),(0,1)):
        t=make(f,m,K,b)
        if t: yield (f,m,K,b),t
CM='''#include <stdio.h>
#include <stdlib.h>
#include <stdbool.h>
#include "l.h"
static long count,frees,bad,fail; void *__real_malloc(size_t); void *__real_calloc(size_t,size_t); void *__real_aligned_alloc(size_t,size_t); void __real_free(void*);
#define G if(++count==fail){bad++;return NULL;}
void *__wrap_malloc(size_t n){G return __real_malloc(n);} void *__wrap_calloc(size_t n,size_t m){G return __real_calloc(n,m);} void *__wrap_aligned_alloc(size_t a,size_t n){G return __real_aligned_alloc(a,n);} void __wrap_free(void*p){if(p)frees++;__real_free(p);}
int main(void){for(int c=0;c<2;c++)for(size_t n=0;n<12;n++)for(fail=0;fail<12;fail++){count=frees=bad=0;(void)go(c,n,c*3+n%4,n%7+2);if(count-bad!=frees){printf("leak c %d n %zu fail %ld\\n",c,n,fail);return 1;}}return 0;}
'''
def one(j):
    c,k,t,run=j
    with tempfile.TemporaryDirectory() as d:
        pathlib.Path(d,'a.nl').write_text(t); R=[]
        for e in(['--check','a.nl'],['--emit-c-library','l','a.nl']): p=subprocess.run([c,*e],cwd=d,capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',p.stderr+p.stdout); R.append('ok' if p.returncode==0 else m[1] if m and p.returncode in(3,4) else f'exit {p.returncode}')
        r='-'
        if run and R[1]=='ok':
            pathlib.Path(d,'m.c').write_text(CM); g=subprocess.run(['gcc','-std=c17','-O1','-g0','-fsanitize=address,undefined','-fno-sanitize-recover=all','-I.','l.c','m.c','-o','x',*('-Wl,--wrap='+x for x in('malloc','calloc','aligned_alloc','free'))],cwd=d,capture_output=True,text=True)
            x=None if g.returncode else subprocess.run(['./x'],cwd=d,capture_output=True,text=True); r='BUILD '+g.stderr[:200] if x is None else 'clean' if x.returncode==0 else 'REPORT '+(re.search(r'ERROR: (\w+: [\w-]+)|runtime error: .*',x.stderr) or [x.stdout+x.stderr[:80]])[0]
    return k,R,r
def ask(c,run):
    with ThreadPoolExecutor(4) as x: return {k:(R,r) for k,R,r in x.map(one,[(os.path.abspath(c),k,t,run) for k,t in every()])}
if __name__=='__main__':
    a=[x for x in sys.argv[1:] if x!='--run']; run='--run' in sys.argv; E=list(every()); print('right',sum(not k[3] for k,_ in E),'wrong',sum(k[3] for k,_ in E),'sha256',hashlib.sha256(''.join(t for _,t in E).encode()).hexdigest())
    V=[(c,ask(c,run)) for c in a]; C=collections.Counter
    for c,R in V:
        print(f'\n{os.path.basename(c)}: | fact | '+' | '.join(MERGE)+' |   (right accepted of 8 : WRONG accepted of 8, by --check or C)')
        for f in FACT: print(f'  {f:10} | '+' | '.join('-' if (f,m,1,0) not in R else f'{sum(R[f,m,K,0][0]==["ok","ok"] for K in range(1,9))} : {sum("ok" in R[f,m,K,1][0] for K in range(1,9))}' for m in MERGE)+' |')
        print('  check and C differ:',sum((r[0][0]=='ok')!=(r[0][1]=='ok') for r in R.values()),'| right, refused with',C(r[0][0] for k,r in R.items() if not k[3] and r[0][0]!='ok').most_common(5),'| wrong, refused with',C(r[0][0] for k,r in R.items() if k[3] and r[0][0]!='ok').most_common(6))
        if run: print('  run, right ones:',C(r[1] for k,r in R.items() if not k[3] and r[1]!='-').most_common(4),'| wrong ones:',C(r[1] for k,r in R.items() if k[3] and r[1]!='-').most_common(5))
    if len(V)>1:
        N,O=V[0][1],V[1][1]; print('\nright ones that',os.path.basename(a[1]),'accepts and',os.path.basename(a[0]),'refuses:',[k[:3] for k in N if not k[3] and any(x=='ok'!=y for x,y in zip(O[k][0],N[k][0]))][:20])
