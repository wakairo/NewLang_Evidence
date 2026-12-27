from own2h import *
import own2h
base=own2h.T
def setT(pkg,make,end):
    own2h.T=base.replace("struct Lease { p: ptr<Node>, a: Allocation, d: LifetimeDomain }",pkg).replace("let l = Lease { p: p, a: allocation, d: life };",make)
    s=own2h.T;i=s.index('fn end(');j=s.index('HELP');own2h.T=s[:i]+end+'\n'+s[j:]
W="loan_read(life) { |x| let r = ref_from_ptr(write, p, x); replace(r@payload, u8(9)) }"
R="loan_read(life) { |x| let r = ref_from_ptr(read, p, x); read(r@payload) }"
FIN="let e = loan_exclusive_read(life) { |x| destroy(p, x) }; let f = erase_slot<Node>(e); finalize_domain(life); "
S={'Part':("struct Part { p: ptr<Node>, a: Allocation }","let l = Part { p: p, a: allocation };","",
      FIN+"let Part { p: pp, a: aa } = m; deallocate(aa, f);"),
   'Part with d':("struct Part { p: ptr<Node>, d: LifetimeDomain }","let l = Part { p: p, d: life };","",None),
   'only a':("struct Unused { v: u8 }","let l = allocation;","",FIN+"deallocate(m, f);"),
   'only a in struct':("struct Part { a: Allocation, v: u8 }","let l = Part { a: allocation, v: u8(3) };","",FIN+"let Part { a: aa, v } = m; deallocate(aa, f);"),
   'domain':("struct Unused { v: u8 }","let l = usize(0);","",None)}
for k,(pkg,mk,en,fin) in S.items():
    if not fin: continue
    setT(pkg,mk,en)
    A=lambda v:f" let got = {R}; assert(got == u8({v})); "
    go(k+' plain',f"let m = l; {A(7)}{fin}")
    go(k+' same',f"let m = if ({I}) {{ l }} else {{ l }}; {A(7)}{fin}")
    go(k+' write one arm',f"let m = if ({I}) {{ let old = {W}; l }} else {{ l }}; {fin}")
    go(k+' write one arm, value',f"let m = if ({I}) {{ let old = {W}; l }} else {{ l }}; let got = {R}; assert(got == if ({I}) {{ u8(9) }} else {{ u8(7) }}); {fin}")
    go(k+' write one arm, wrong 7',f"let m = if ({I}) {{ let old = {W}; l }} else {{ l }}; {A(7)}{fin}",good=False)
    go(k+' write one arm, div by payload-7',f"let m = if ({I}) {{ let old = {W}; l }} else {{ l }}; let got = {R}; let z = u8(1) / (got - u8(7)); {fin}",good=False)
    go(k+' write both arms same',f"let m = if ({I}) {{ let old = {W}; l }} else {{ let old = {W}; l }}; {A(9)}{fin}")
    go(k+' destroy in one arm',f"let m = if ({I}) {{ let e = loan_exclusive_read(life) {{ |x| destroy(p, x) }}; let q = erase_slot<Node>(e); l }} else {{ l }}; {fin}",good=False)
    go(k+' swap two',f"let m = if ({I}) {{ l }} else {{ l }}; let m2 = l; {fin}",good=False)
# the domain alone
setT("struct Unused { v: u8 }","let l = usize(0);","")
D="let e = loan_exclusive_read(m) { |x| destroy(p, x) }; let f = erase_slot<Node>(e); finalize_domain(m); deallocate(allocation, f);"
RM=R.replace('life','m')
go('domain same',f"let m = if ({I}) {{ life }} else {{ life }}; let got = {RM}; assert(got == u8(7)); {D}")
go('domain write one arm',f"let m = if ({I}) {{ let old = {W}; life }} else {{ life }}; {D}")
go('domain write one arm, wrong 7',f"let m = if ({I}) {{ let old = {W}; life }} else {{ life }}; let got = {RM}; assert(got == u8(7)); {D}",good=False)
