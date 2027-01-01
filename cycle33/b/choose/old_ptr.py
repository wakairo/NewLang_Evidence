# A Copy of the ptr, kept from before the choice, must not be usable after it. Spec 34.2: use the ptr of the chosen package.
from probe import *
one=lambda n,v:f"match try_allocate_one<Letter>() {{ None => {{ u8(0) }}, Some(g{n}) => {{ let OneBacking {{ allocation: m{n}, raw: w{n} }} = g{n}; let s{n} = into_slot<Letter>(w{n}); let d{n} = lifetime_domain(); let r{n} = loan_read(d{n}) {{ |q| initialize(s{n}, Letter {{ seal: u8({v}) }}, q) }}; let {n} = Cabinet::Sealed(Claim {{ root: r{n}, room: m{n}, rule: d{n} }}); "
def prog(pick,last):
    return base("own")+"export(c) fn go(i: u8) -> u8 { "+one("a",5)+"match open_letter(u8(6)) { Vacant => { close_letter(a) }, Sealed(pb) => { let b = Cabinet::Sealed(pb); "+pick+" "+last+" }, } }, } }\n"
for w,p in(("runtime",IN),("always-b","let x = close_letter(a); let k = b;")):
    run("keep-nothing-"+w,prog(p,"close_letter(k)"))
    run("use-old-ptr-"+w,prog(p,"match k { Vacant => { u8(0) }, Sealed(c) => { let Claim { root, room, rule } = c; let v = loan_read(rule) { |q| let t = ref_from_ptr(read, ra, q); read(t@seal) }; let z = close_letter(Cabinet::Sealed(Claim { root: root, room: room, rule: rule })); v }, }"))
