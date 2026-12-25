"""A result that is a different value on each way: is what is known of the first way used for the others?"""
from ret import *
import runpy
L=runpy.run_path('/tmp/pr/tests/p2475/limits.py');pr=runpy.run_path('/tmp/w/pairs.py',run_name='m')
def make(n,bad,kind,good=False,swap=False,rel=False):
    a,b=('i','j') if not swap else ('j','i')
    if not bad: a=b='i'
    LK="link(a, Option<ptr<Node>>::Some(b), stable); link(b, Option<ptr<Node>>::Some(a), stable)"
    fns=pr['SET']+pr['VAL']+pr['JOIN']+f"""fn step(on: bool, a: ptr<Node>, b: ptr<Node>, i: usize, j: usize, stable: ref<read,LifetimeDomain>) -> usize {{ if (on) {{ {LK}; return {a}; }} else {{ link(a, Option<ptr<Node>>::None, stable); link(b, Option<ptr<Node>>::None, stable); return {b}; }} }}
fn whole(on: bool, a: ptr<Node>, b: ptr<Node>, i: usize, j: usize, stable: ref<read,LifetimeDomain>) -> usize {{ let r = step(on, a, b, i, j, stable); part(b, stable); r }}
"""
    fns+=f"""fn mix(on: bool, a: ptr<Node>, b: ptr<Node>, i: usize, j: usize, stable: ref<read,LifetimeDomain>) -> usize {{ let r = if (on) {{ {LK}; {a} }} else {{ link(a, Option<ptr<Node>>::None, stable); link(b, Option<ptr<Node>>::None, stable); {b} }}; part(b, stable); r }}
"""
    body="";
    for k in range(1,n+1):
        if k>1:body+=L['end'](k-1)
        body+=f"let f{k} = chance();\n"
        if kind=='call':body+=f"let r{k} = loan_read(life) {{ |stable| whole(f{k}, p0, p{k}, i, j, stable) }};\n"
        if kind=='mix':body+=f"let r{k} = loan_read(life) {{ |stable| mix(f{k}, p0, p{k}, i, j, stable) }};\n"
        if kind=='flat':body+=f"let r{k} = loan_read(life) {{ |stable| step(f{k}, p0, p{k}, i, j, stable) }};\n"+pr['PART'](k)
        if kind=='if':body+=f"let r{k} = if (f{k}) {{ loan_read(life) {{ |stable| {LK.replace('a,','p0,').replace('Some(a)','Some(p0)').replace('(b,','(p%d,'%k).replace('Some(b)','Some(p%d)'%k)} }}; {a} }} else {{ {b} }};\n"+pr['PART'](k)
    body+=L['end'](n)
    use=pr['nxt'](0)+f"let z = loan_read(arr) {{ |q| let t = array_span(q); read(element(t, r1)) }};\n"
    if good:use=pr['nxt'](0)+f"if (r1 < usize(6)) {{ let z = loan_read(arr) {{ |q| let t = array_span(q); read(element(t, r1)) }}; }} else {{ unit }};\n"
    t=L['program'](n+1,fns,'\0',use)
    pre,post=t.split('\0')
    for k in range(1,n+1):post=post.replace(L['end'](k),'')
    t=pre+'\0'+post
    t=t.replace("let pick = chance();\n","let arr = Array<u8,6>{u8(1), u8(2), u8(3), u8(4), u8(5), u8(6)};\n").replace('\0',body)
    if rel:
        t=t.replace("let t = array_span(q);","let t = subspan(array_span(q), usize(0), m);").replace(f"if (r1 < usize(6))",f"if (r1 < m)")
        return t.replace("fn main() -> unit {\n","fn go(i: usize, j: usize, m: usize, k: usize) -> unit { if (m <= usize(6)) { if (i < m) { if (j < k) {\n",1).rstrip()[:-1]+"} else { unit } } else { unit } } else { unit } }\nfn main() -> unit { go(usize(1), usize(5), usize(2), usize(9)) }\n"
    return t.replace("fn main() -> unit {\n","fn go(i: usize, j: usize) -> unit { if (i < usize(6)) {\n",1).rstrip()[:-1]+"} else { unit } }\nfn main() -> unit { go(usize(1), usize(9)) }\n"
if __name__=='__main__':
    for kind in sys.argv[1].split(','):
        for lab,kw in(('BAD',dict(bad=1)),('BAD swapped',dict(bad=1,swap=1)),('GOOD same',dict(bad=0)),('GOOD checked',dict(bad=1,good=1))):
            for n in(1,2,5,8):
                r=run(make(n,**kw,kind=kind,rel=True),'01');print(kind,lab,n,[x[:4] for x in r],flush=True)
