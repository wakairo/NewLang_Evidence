# Arguments whose own check replaces the world (match, if, loan, calls), in each position, on ASan compilers
import sys; sys.path.insert(0,'/home/user/w/arg'); from arg import *
import itertools
P="enum Tag { A, B, }\nstruct Pt { a: usize, b: usize }\nfn two(a: usize, b: usize) -> usize { if (a < b) { a } else { b } }\nfn one(a: usize) -> usize { a }\nfn early(k: bool, a: usize) -> usize { if (k) { return a; } else { unit }; let q = if (a < usize(3)) { a } else { usize(1) }; q }\nfn opt(k: bool) -> Option<usize> { if (k) { Option<usize>::Some(usize(2)) } else { Option<usize>::None } }\n"
A={
'if':"if (k) { usize(1) } else { usize(2) }",
'match':"match opt(k) { None => { usize(0) }, Some(v) => { v }, }",
'early':"early(k, usize(4))",
'loop':"loop (i = usize(0)) { if (i < usize(3)) { continue(i + usize(1)); } else { break i; } }",
'loan':"loan_write(x) { |w| store(w, usize(3)); usize(1) }",
'loanr':"loan_read(x) { |r| read(r) }",
'alloc':"match try_allocate_one<Node>() { None => { usize(0) }, Some(first) => { "+FIRST+" usize(1) }, }",
'alloc-if':"match try_allocate_one<Node>() { None => { usize(0) }, Some(first) => { if (k) { "+FIRST+" usize(1) } else { "+FIRST+" usize(2) } }, }",
'alloc-call':"match try_allocate_one<Node>() { None => { usize(0) }, Some(first) => { num(first) }, }",
'block':"{ let y = if (k) { usize(1) } else { usize(2) }; y }",
'span':"loan_read(ar) { |s| read(element(s, usize(1))) }",
}
W={'arg1':"let z = two({}, usize(1));",'arg2':"let z = two(usize(1), {});",'nest':"let z = one(one({}));",'init':"let z = Pt {{ a: {}, b: usize(1) }};",'init2':"let z = Pt {{ a: usize(1), b: {} }};",'match':"let z = match Option<usize>::Some({}) {{ None => {{ usize(0) }}, Some(v) => {{ v }}, }};",'assert':"assert({} < usize(9));",'store':"loan_write(x) {{ |w| store(w, {}) }};"}
os.makedirs('/home/user/w/arg/w',exist_ok=True); jobs=[]
num=f"fn num(x: OneBacking) -> usize {{ {release('x')} usize(3) }}\n"
for (a,x),(w,y) in itertools.product(A.items(),W.items()):
    pre=("let x = usize(5); " if 'loan' in a or w=='store' else '')+("let ar = [usize(1), usize(2)]; " if a=='span' else '')
    t="struct Node { next: Option<ptr<Node>>, payload: u8, }\n"+P.split('\n',1)[1]+num+f"fn g(k: bool) -> unit {{ {pre}{y.format(x)} unit }}\nfn main() -> unit {{ g(true); g(false); unit }}\n"
    p=f'/home/user/w/arg/w/{a}.{w}.nl'; open(p,'w').write(t); jobs.append((a,w,p))
def one(c,p):
    out=[]
    for o in (['--check'],[]):
        r=subprocess.run([c,*o,p],capture_output=True,text=True,env={**os.environ,'ASAN_OPTIONS':'detect_leaks=0'})
        m=re.search(r'AddressSanitizer: (\S+)|runtime error',r.stderr); q=re.search(r'\[([A-Z][A-Z0-9-]+)\]',r.stderr)
        out.append('ASAN' if m else f"{r.returncode}{' '+q[1] if q else ''}")
    return out[0] if out[0]==out[1] else '/'.join(out)
cs=sys.argv[1:]
with ThreadPoolExecutor(4) as ex: res=list(ex.map(lambda j:[one(c,j[2]) for c in cs],jobs))
for j,r in zip(jobs,res): print(f"{j[0]:11}{j[1]:7}",' | '.join(r) if len(set(r))>1 else r[0])
