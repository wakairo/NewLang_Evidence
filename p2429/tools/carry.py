S='struct Node { p: u8, q: u8 }\n'
G='let OneBacking { allocation, raw } = g; let a = allocation; let v = into_slot<Node>(raw); '
I='let p = loan_read(d) { |s| initialize(v, Node { p: u8(1), q: u8(2) }, s) }; '
E='let e = loan_exclusive_read(d) { |z| destroy(p, z) }; let f = erase_slot<Node>(e); deallocate(a, f); '
def m(some,none='unit',g='g'): return f'match try_allocate_one<Node>() {{ None => {{ {none} }}, Some({g}) => {{ {some} }}, }}'
def r(x): 
    import re; return re.sub(r'\b([gdavpef])\b(?!:)',r'\g<1>o',x)
out={}
# ptr carried as loop value
OI=r(G)+'let doo = lifetime_domain(); '.replace('doo','do')+r(I)
FE='finalize_domain(d); '
def f(b): return S+'fn f(n: usize) -> unit { '+b+' }\nfn main() -> unit { f(usize(2)); unit }\n'
OG=lambda inner: m(OI+inner+r(E)+'finalize_domain(do); unit',g='go')
out['carry']=f(OG('loop (i = usize(0), w = po) { if (i < n) { '+m(G+'let d = lifetime_domain(); '+I+E+FE+'unit')+'; continue(i + usize(1), w); } else { break unit; } }; '))
out['carrynew']=f(OG('loop (i = usize(0), w = po) { if (i < n) { '+m(G+'let d = lifetime_domain(); '+I+E+FE+'continue(i + usize(1), p);',none='continue(i + usize(1), w);')+' } else { break unit; } }; '))
out['carryuse']=f(OG('loop (i = usize(0), w = po) { if (i < n) { '+m(G+'let d = lifetime_domain(); '+I+E+'let k = loan_read(do) { |s| let r = ref_from_ptr(read, w, s); read(r@p) }; '+FE+'continue(i + usize(1), p);',none='continue(i + usize(1), w);')+' } else { break unit; } }; '))
# pointer in struct field of outer place
SP='struct H { p: ptr<Node>, q: u8 }\n'
out['cell']=SP+f(OG('let c = H { p: po, q: u8(1) }; loop (i = usize(0)) { if (i < n) { '+m(G+'let d = lifetime_domain(); '+I+'loan_write(c) { |h| store(h@p, p) }; '+E+FE+'unit')+'; continue(i + usize(1)); } else { break unit; } }; '))
out['cellarr']=f(OG('let c = Array<ptr<Node>, 1>{po}; loop (i = usize(0)) { if (i < n) { '+m(G+'let d = lifetime_domain(); '+I+'loan_write(c) { |h| let t = array_span(h); store(element(t, usize(0)), p) }; '+E+FE+'unit')+'; continue(i + usize(1)); } else { break unit; } }; '))
out['breakptr']=f(OG('let w = loop (i = usize(0)) { if (i < n) { '+m(G+'let d = lifetime_domain(); '+I+E+FE+'break p;')+' continue(i + usize(1)); } else { break po; } }; '))
out['outernode']=f(OG('loop (i = usize(0)) { if (i < n) { loan_read(do) { |s| let r = ref_from_ptr(write, po, s); store(r@p, u8(7)) }; '+m(G+'let p = loan_read(do) { |s| initialize(v, Node { p: u8(1), q: u8(2) }, s) }; let e = loan_exclusive_read(do) { |z| destroy(p, z) }; let f = erase_slot<Node>(e); deallocate(a, f); unit')+'; continue(i + usize(1)); } else { break unit; } }; '))
out['outerfree']=f(OG('loop (i = usize(0)) { if (i < n) { '+r(E)+'continue(i + usize(1)); } else { break unit; } }; '))
out['doublefinal']=f(m(G+'let d = lifetime_domain(); '+I+E+FE+FE+'unit'))
out['oldvalue']=f(OG('loop (i = usize(0)) { if (i < n) { let k = loan_read(do) { |s| let r = ref_from_ptr(read, po, s); read(r@p) }; assert(k == u8(1)); loan_read(do) { |s| let r = ref_from_ptr(write, po, s); store(r@p, u8(7)) }; '+m(G+'let d = lifetime_domain(); '+I+E+FE+'unit')+'; continue(i + usize(1)); } else { break unit; } }; '))
for k,t in out.items(): open(k+'.nl','w').write(t)
