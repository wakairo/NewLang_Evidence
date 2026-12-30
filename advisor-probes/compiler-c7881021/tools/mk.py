import re
P='/home/user/probes/advisor-probes/compiler-569d7452/owner-sums/09_open_function.nl'
b=open(P).read(); pre=b[:b.index('fn main()')]
CL=pre[pre.index('fn close_letter'):pre.index('fn open_letter')]; OP=pre[pre.index('fn open_letter'):]
TY=pre[:pre.index('fn close_letter')]
def w(n,s): open(n+'.nl','w').write(s)
U='let c = open_letter(u8(5)); let n = close_letter(c); assert(n == u8(5) || n == u8(0))'
M=lambda x:'fn main() -> unit {\n    '+x+'\n}\n'
D={}
D['00_base']=pre+M(U)
D['01_two_seq']=pre+M(U+';\n    let d = open_letter(u8(6)); let m = close_letter(d); assert(m == u8(6) || m == u8(0))')
D['02_two_alive']=pre+M('let c = open_letter(u8(5)); let d = open_letter(u8(6)); let m = close_letter(d); let n = close_letter(c); assert(n == u8(5) || n == u8(0)); assert(m == u8(6) || m == u8(0))')
D['03_in_helper']=pre+'fn work() -> u8 { let c = open_letter(u8(5)); close_letter(c) }\n'+M('let n = work(); assert(n == u8(5) || n == u8(0))')
D['04_in_loop']=pre+M('loop (i = u8(0)) { if (i < u8(3)) { let c = open_letter(i); let n = close_letter(c); assert(n <= u8(3)); continue(i + u8(1)); } else { break; } }')
D['05_match_in_main']=pre+M('match open_letter(u8(5)) { Vacant => { unit }, Sealed(claim) => { let n = close_letter(Cabinet::Sealed(claim)); assert(n == u8(5)) }, }')
D['06_match_named']=pre+M('let c = open_letter(u8(5)); match c { Vacant => { unit }, Sealed(claim) => { let n = close_letter(Cabinet::Sealed(claim)); assert(n == u8(5)) }, }')
D['07_error_code']=pre.replace('Vacant, Sealed','Failed(u8), Sealed').replace('Vacant => { u8(0) }','Failed(why) => { why }').replace('Cabinet::Vacant','Cabinet::Failed(u8(9))')+M('let c = open_letter(u8(5)); let n = close_letter(c); assert(n == u8(5) || n == u8(9))')
D['08_flag_first']=pre.replace('(v: u8) -> Cabinet {','(v: u8) -> Cabinet {\n    if (v == u8(0)) { return Cabinet::Vacant; } else { unit };')+M(U)
D['09_flag_ifelse']=pre.replace('fn open_letter','fn open_raw')+'fn open_letter(v: u8) -> Cabinet { if (v == u8(0)) { Cabinet::Vacant } else { open_raw(v) } }\n'+M(U)
D['10_relay_open']=pre+'fn again(v: u8) -> Cabinet { open_letter(v) }\n'+M(U.replace('open_letter','again'))
D['11_some_first']=pre.replace(OP,re.sub(r'(        None => \{ Cabinet::Vacant \},\n)(.*?\n        \},\n)',r'\2\1',OP,flags=re.S))+M(U)
D['12_close_twoargs']=pre.replace('close_letter(displaced: Cabinet)','close_letter(displaced: Cabinet, none: u8)').replace('{ u8(0) }','{ none }')+M('let c = open_letter(u8(5)); let n = close_letter(c, u8(0)); assert(n == u8(5) || n == u8(0))')
D['13_beside_owner']=pre+M('match try_heap_array<u8>(usize(4)) { None => { unit }, Some(a) => { '+U+'; release_heap(a) }, }')
D['14_unknown_flag']=pre+'fn try_put(c: Cabinet, full: bool) -> Cabinet { if (full) { c } else { let n = close_letter(c); Cabinet::Vacant } }\n'+M('let c = open_letter(u8(5)); let d = try_put(c, true); let n = close_letter(d); assert(n == u8(5) || n == u8(0))')
D['15_keep_then_replace']=pre+M('let cab = Cabinet::Vacant; let c = open_letter(u8(5)); let old = loan_write(cab) { |w| replace(w, c) }; let a = close_letter(old); let n = close_letter(cab); assert(n == u8(5) || n == u8(0))')
OP2=OP.replace('let place = into_slot<Letter>(raw);','if (v == u8(7)) { deallocate(room, raw); return Cabinet::Vacant; } else { unit };\n            let place = into_slot<Letter>(raw);')
D['16_early_reject']=TY+CL+OP2+M(U)
D['17_nested_success']=pre+M('let c = open_letter(u8(5)); let e = match c { Vacant => { u8(0) }, Sealed(claim) => { let n = close_letter(Cabinet::Sealed(claim)); n }, }; assert(e == u8(5) || e == u8(0))')
# bad controls
D['90_BAD_leak']=pre+M('let c = open_letter(u8(5)); unit')
D['91_BAD_double']=pre+M('let c = open_letter(u8(5)); let n = close_letter(c); let m = close_letter(c); unit')
D['92_BAD_assume']=pre+M('let c = open_letter(u8(5)); let n = close_letter(c); let z = u8(10) / n; unit')
hTY='struct Claim { data: HeapArray<u8>, seal: u8 }\nsum Cabinet { Vacant, Sealed(Claim), }\n\n'
hCL='fn close_letter(displaced: Cabinet) -> u8 {\n    match displaced {\n        Vacant => { u8(0) },\n        Sealed(claim) => {\n            let Claim { data, seal } = claim;\n            release_heap(data);\n            seal\n        },\n    }\n}\n\n'
hOP='fn open_letter(v: u8) -> Cabinet {\n    match try_heap_array<u8>(usize(4)) {\n        None => { Cabinet::Vacant },\n        Some(raw) => {\n            Cabinet::Sealed(Claim { data: raw, seal: v })\n        },\n    }\n}\n\n'
for n,s in D.items():
    w('own/'+n,s)
    h=s.replace(OP2,hOP.replace('            Cabinet::Sealed','            if (v == u8(7)) { release_heap(raw); return Cabinet::Vacant; } else { unit };\n            Cabinet::Sealed'))
    for a,c in ((TY,hTY),(CL,hCL),(OP,hOP)):
        h=h.replace(a,c)
    if 'into_slot' in h or 'finalize_domain' in h: # variants: transform by redoing edits
        hp=hTY+hCL+hOP
        if n.startswith('07'): hp=hp.replace('Vacant, Sealed','Failed(u8), Sealed').replace('Vacant => { u8(0) }','Failed(why) => { why }').replace('Cabinet::Vacant','Cabinet::Failed(u8(9))')
        if n.startswith('08'): hp=hp.replace('(v: u8) -> Cabinet {','(v: u8) -> Cabinet {\n    if (v == u8(0)) { return Cabinet::Vacant; } else { unit };')
        if n.startswith('09'): hp=hp.replace('fn open_letter','fn open_raw')
        if n.startswith('11'): hp=hp.replace(hOP,re.sub(r'(        None => \{ Cabinet::Vacant \},\n)(.*?\n        \},\n)',r'\2\1',hOP,flags=re.S))
        if n.startswith('12'): hp=hp.replace('close_letter(displaced: Cabinet)','close_letter(displaced: Cabinet, none: u8)').replace('{ u8(0) }','{ none }')
        if n.startswith('16'): hp=hTY+hCL+hOP.replace('            Cabinet::Sealed','            if (v == u8(7)) { release_heap(raw); return Cabinet::Vacant; } else { unit };\n            Cabinet::Sealed')
        h=hp+s[s.index('fn open_letter(v: u8) -> Cabinet { if' ) if n.startswith('09') else s.index('fn main()'):]
    w('heap/'+n,h)
