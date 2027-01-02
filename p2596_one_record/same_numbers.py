import subprocess,collections,os,sys,itertools
from concurrent.futures import ThreadPoolExecutor as P
os.makedirs('/tmp/o/col',exist_ok=True)
def prog(i,j,k,form,bad):
    pad=lambda n,p:''.join(f'let {p}{x} = u8({x}); ' for x in range(n))
    v='u8(9)' if bad else 'u8(2)'
    E=pad(i,'a')+f'store(r, {v}); return u8(0);'
    L='loop (n = u8(0)) { %s if (n < u8(2)) { continue(n + u8(1)); } else { break u8(0); } };'
    body={'loop':L%('if (b) { '+E+' } else { unit };'),
     'bare':'if (b) { loop (n = u8(0)) { if (n < u8(2)) { continue(n + u8(1)); } else { '+E+' } } } else { unit };',
     'if':'if (b) { '+E+' } else { unit };',
     'ifif':'if (b) { if (d) { '+E+' } else { unit } } else { unit };'}[form]
    return f'''fn f(r: ref<write, u8>, b: bool, d: bool) -> u8 {{ {body} {pad(j,'c')}store(r, u8(1)); {pad(k,'e')}u8(0) }}
fn g(b: bool, d: bool) -> u8 {{ let i = u8(0); let z = loan_write(i) {{ |r| f(r, b, d) }}; let a4 = Array<u8, 4> {{ u8(0), u8(1), u8(2), u8(3) }};
 loan_read(a4) {{ |s| read(element(array_span(s), usize(i))) }} }}
fn main() -> unit {{ let x = g(true, true); let y = g(false, true); unit }}
'''
bins=sys.argv[1:]
rows=[(i,j,k,f,b) for f in('if','ifif','bare','loop') for i in (0,1,2) for j in range(24) for k in(0,) for b in(0,1)]
def one(a):
    p='/tmp/o/col/%d_%d_%d_%s_%d.nl'%a; open(p,'w').write(prog(*a)); return a,[subprocess.run([b,'--check',p],capture_output=True) for b in bins]
C=collections.Counter()
with P(4) as p:
    for a,rs in p.map(one,rows):
        for b,q in zip(bins,rs):
            code=q.stderr.split(b'[')[1].split(b']')[0].decode() if b'[' in q.stderr else ''
            C[b[-3:],a[3],'bad' if a[4] else 'good',q.returncode,code]+=1
for k in sorted(C): print(k,C[k])
