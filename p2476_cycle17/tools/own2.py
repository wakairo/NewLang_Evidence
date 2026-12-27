import subprocess,sys,re
C=sys.argv[1]
def cc(*a):return subprocess.run(a,capture_output=True,text=True,timeout=120)
T="""struct Lease { p: ptr<Node>, a: Allocation, d: LifetimeDomain }
struct Node { next: Option<ptr<Node>>, payload: u8 }
fn end(l: Lease, want: u8) -> unit {
    let Lease { p, a, d } = l;
    let got = loan_read(d) { |x| let r = ref_from_ptr(read, p, x); read(r@payload) };
    assert(got == want);
    let e = loan_exclusive_read(d) { |x| destroy(p, x) };
    let f = erase_slot<Node>(e); finalize_domain(d); deallocate(a, f); unit
}
HELP
fn work(n: usize) -> unit {
    match try_allocate_one<Node>() { None => { unit }, Some(bundle) => {
        let OneBacking { allocation, raw } = bundle;
        let s = into_slot<Node>(raw); let life = lifetime_domain();
        let p = loan_read(life) { |x| initialize(s, Node { next: Option<ptr<Node>>::None, payload: u8(7) }, x) };
        PRE
        let l = Lease { p: p, a: allocation, d: life };
        BODY
        unit } }
}
fn main() -> unit { work(usize(1)); work(usize(3)); unit }
"""
I="n < usize(2)"
def w(v):return f"let l2 = l; let Lease {{ p, a, d }} = l2; let old = loan_read(d) {{ |x| let r = ref_from_ptr(write, p, x); replace(r@payload, u8({v})) }}; "
OK={
'both':f"let m = if ({I}) {{ l }} else {{ l }}; end(m, u8(7));",
'one name':f"let m = if ({I}) {{ l }} else {{ let q = l; q }}; end(m, u8(7));",
'arms compute':f"let m = if ({I}) {{ let z = n + usize(1); assert(z == usize(2)); l }} else {{ l }}; end(m, u8(7));",
'local write in one arm':f"let c = u8(1); let m = if ({I}) {{ let o = loan_write(c) {{ |z| replace(z, u8(2)) }}; l }} else {{ l }}; assert(c == if ({I}) {{ u8(2) }} else {{ u8(1) }}); end(m, u8(7));",
'local write in both':f"let c = u8(1); let m = if ({I}) {{ let o = loan_write(c) {{ |z| replace(z, u8(2)) }}; l }} else {{ let o = loan_write(c) {{ |z| replace(z, u8(3)) }}; l }}; end(m, u8(7));",
'nested if':f"let m = if ({I}) {{ if (n < usize(1)) {{ l }} else {{ l }} }} else {{ l }}; end(m, u8(7));",
'nested twice':f"let m = if ({I}) {{ l }} else {{ l }}; let k = if (n < usize(1)) {{ m }} else {{ let g = m; g }}; end(k, u8(7));",
'else if':f"let m = if ({I}) {{ l }} else if (n < usize(3)) {{ l }} else {{ l }}; end(m, u8(7));",
'no name':f"end(if ({I}) {{ l }} else {{ l }}, u8(7));",
'match':f"let o = if ({I}) {{ Option<u8>::Some(u8(1)) }} else {{ Option<u8>::None }}; let m = match o {{ None => {{ l }}, Some(z) => {{ l }}, }}; end(m, u8(7));",
'match rename':f"let o = if ({I}) {{ Option<u8>::Some(u8(1)) }} else {{ Option<u8>::None }}; let m = match o {{ None => {{ l }}, Some(z) => {{ let q = l; q }}, }}; end(m, u8(7));",
'if in match':f"let o = Option<u8>::Some(u8(1)); let m = match o {{ None => {{ l }}, Some(z) => {{ if ({I}) {{ l }} else {{ l }} }}, }}; end(m, u8(7));",
'an if around a loop':f"let m = if ({I}) {{ loop (i = usize(0)) {{ if (i < n) {{ continue(i + usize(1)); }} else {{ break unit; }} }}; l }} else {{ l }}; end(m, u8(7));",
'in a loop, break':f"loop (i = usize(0)) {{ if (i < n) {{ continue(i + usize(1)); }} else {{ let m = if ({I}) {{ l }} else {{ l }}; end(m, u8(7)); break unit; }} }};",
'a function returns it':"let m = pick(l, n); end(m, u8(7));",
'a function returns it, return':"let m = pick2(l, n); end(m, u8(7));",
'node write in one arm':f"let m = if ({I}) {{ let k = set(l, u8(9)); k }} else {{ l }}; end(m, if ({I}) {{ u8(9) }} else {{ u8(7) }});",
}
HELP="""fn pick(l: Lease, n: usize) -> Lease { if (n < usize(2)) { l } else { let q = l; q } }
fn pick2(l: Lease, n: usize) -> Lease { if (n < usize(2)) { return l; } else { let q = l; return q; } }
fn set(l: Lease, v: u8) -> Lease { let Lease { p, a, d } = l; let old = loan_read(d) { |x| let r = ref_from_ptr(write, p, x); replace(r@payload, v) }; Lease { p: p, a: a, d: d } }
"""
def help_for(b):
    return '\n'.join(l for l in HELP.splitlines() if re.match(r'fn (\w+)',l)[1]+'(' in b)
# write to the node before the lease is made, in an arm of the choice through the pointer that stays outside
OK2={'node write before':"let old = if (n < usize(2)) { loan_read(life) { |x| let r = ref_from_ptr(write, p, x); replace(r@payload, u8(9)) } } else { u8(7) };"}
BAD={
'one arm ends it':f"let m = if ({I}) {{ l }} else {{ end(l, u8(7)); l }}; end(m, u8(7));",
'old name after':f"let m = if ({I}) {{ l }} else {{ l }}; end(l, u8(7));",
'both names after':f"let m = if ({I}) {{ l }} else {{ l }}; end(m, u8(7)); end(l, u8(7));",
'never ended':f"let m = if ({I}) {{ l }} else {{ l }};",
'dropped':f"let m = if ({I}) {{ l }} else {{ l }}; end(m, u8(7)); let z = m;",
'pointer after':f"let m = if ({I}) {{ l }} else {{ l }}; end(m, u8(7)); let z = loan_read_ptr(p) {{ |r| read(r@payload) }};",
'a loan escapes':f"let m = if ({I}) {{ l }} else {{ l }}; let Lease {{ p, a, d }} = m; let r = loan_read(d) {{ |x| ref_from_ptr(read, p, x) }};",
'one arm drops it':f"let m = if ({I}) {{ l }} else {{ let q = l; u8(1) }}; end(m, u8(7));",
'match, old name after':f"let o = Option<u8>::Some(u8(1)); let m = match o {{ None => {{ l }}, Some(z) => {{ l }}, }}; end(l, u8(7));",
}
def go(name,body,pre='',good=True):
    s=T.replace('HELP',help_for(body)).replace('PRE',pre).replace('BODY',body);open('/tmp/oo.nl','w').write(s)
    a=cc(C,'--check','/tmp/oo.nl');b=cc(C,'/tmp/oo.nl');code=(re.findall(r'\[([A-Z0-9-]+)\]',a.stderr) or [''])[0];run=''
    if b.returncode==0:
        open('/tmp/oo.c','w').write(b.stdout);g=cc('/usr/bin/gcc-14','-std=c17','-Wall','-Wextra','-Werror','-Wno-tautological-compare','-fsanitize=address,undefined','/tmp/oo.c','-o','/tmp/oo')
        r=cc('/tmp/oo') if g.returncode==0 else g;run=f'run {r.returncode} {r.stderr[:200]}'
    print(('ok ' if good else 'BAD'),name,'|',a.returncode,b.returncode,code,run)
for k,v in OK.items():go(k,v)
for k,v in OK2.items():go(k,"let m = if (n < usize(2)) { l } else { l }; end(m, if (n < usize(2)) { u8(9) } else { u8(7) });",v)
for k,v in BAD.items():go(k,v,good=False)
