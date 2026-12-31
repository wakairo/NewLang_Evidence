b='/tmp/w/adv/advisor-probes/compiler-677dd17f/new-programs/%s/c04_choose_by_value.nl'
pre={d:(lambda s:s[:s.index('fn f(a')])(open(b%d).read()) for d in('own','heap')}
O='let a = open_letter(u8(5)); let b = open_letter(u8(6)); '
C='let c = open_letter(u8(7)); '
AB=lambda c:'if (%s) { let x = close_letter(b); a } else { let y = close_letter(a); b }'%c
M='fn main() -> unit { let n = f(u8(1)); let m = f(u8(7)); assert(n <= u8(9)); assert(m <= u8(9)) }'
F=lambda body:'fn f(i: u8) -> u8 { '+body+' }\n'+M
K='sum Kept { Lost, Held(Claim), }\n'

G=lambda body:'fn g(a: Cabinet, i: u8) -> Cabinet { '+body+' }\n'+F('let r = g(open_letter(u8(5)), i); close_letter(r)')
L=lambda body:F('loop (j = u8(0)) { if (j < u8(3)) { '+body+' continue(j + u8(1)); } else { break j; } }')

CH='fn step(j: u8, i: u8) -> u8 { '+O+'let k = '+AB('j == i')+'; close_letter(k) }\n'
CHC='fn step(j: u8, i: u8) -> u8 { '+O+'let k = '+AB('i < u8(3)')+'; close_letter(k) }\n'
TL='fn step(j: u8, i: u8) -> u8 { '+O+'close_letter('+AB('j == i')+') }\n'
HP='fn ch(a: Cabinet, b: Cabinet, p: bool) -> Cabinet { '+AB('p')+' }\nfn step(j: u8, i: u8) -> u8 { '+O+'let k = ch(a, b, j == i); close_letter(k) }\n'
NC='fn step(j: u8, i: u8) -> u8 { '+O+'let x = close_letter(b); close_letter(a) }\n'
EC='fn step(j: u8, i: u8) -> u8 { '+O+'if (j == i) { let x = close_letter(b); close_letter(a) } else { let x = close_letter(a); close_letter(b) } }\n'
LP=lambda c:F('loop (j = u8(0)) { if (j < u8(3)) { let r = '+c+'; continue(j + u8(1)); } else { break j; } }')

Q='let q = open_letter(u8(2)); let v = close_letter(q); '

H='fn ch(a: Cabinet, b: Cabinet, p: bool) -> Cabinet { '+AB('p')+' }\n'
END='assert(n <= u8(9))'
W=lambda src,use:'fn main() -> unit { '+src+use+' }'
S1='let v = match open_letter(u8(2)) { Vacant => { u8(0) }, Sealed(p) => { let z = close_letter(Cabinet::Sealed(p)); u8(2) }, }; '
S2='let q = open_letter(u8(2)); let v = close_letter(q); '
D={}
for sn,src in (('alloc',S1),('field',S2)):
    D[f'{sn}_helper_tail']=H+W(src,O+'let k = ch(a, b, v == u8(2)); let n = close_letter(k); '+END)
    D[f'{sn}_inline_let']=W(src,O+'let k = '+AB('v == u8(2)')+'; let n = close_letter(k); '+END)
    D[f'{sn}_inline_arms']=W(src,O+'let n = if (v == u8(2)) { let x = close_letter(b); close_letter(a) } else { let x = close_letter(a); close_letter(b) }; '+END)
E1=lambda body,ex='':ex+'export(c) fn pick(i: u8) -> u8 { '+O+body+' }'
D['export_helper_tail']=E1('let k = ch(a, b, i < u8(3)); close_letter(k)',H)
D['export_inline_let']=E1('let k = '+AB('i < u8(3)')+'; close_letter(k)')
D['export_inline_arms']=E1('if (i < u8(3)) { let x = close_letter(b); close_letter(a) } else { let x = close_letter(a); close_letter(b) }')
D['export_keep_or_close']='export(c) fn pick(i: u8) -> u8 { let a = open_letter(u8(5)); let k = if (i < u8(3)) { a } else { let x = close_letter(a); Cabinet::Vacant }; close_letter(k) }'
D['export_same_owner_both']='export(c) fn pick(i: u8) -> u8 { let a = open_letter(u8(5)); let k = if (i < u8(3)) { a } else { a }; close_letter(k) }'
D['export_no_choice']='export(c) fn pick(i: u8) -> u8 { let a = open_letter(i); let k = a; close_letter(k) }'
for n,s in D.items():
    for d in pre: open(f'/tmp/w/rt/{d}/{n}.nl','w').write(pre[d]+s+'\n')

