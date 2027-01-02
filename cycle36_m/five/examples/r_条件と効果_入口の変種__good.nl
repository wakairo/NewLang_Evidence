unchecked extern(c) fn h() -> u8;
unchecked extern(c) fn hb() -> bool;
sum Sh { Two(u8), No }
fn f(w: ref<write,Sh>) -> unit { match w { Two(q) => { unit }, No => { store(w, Sh::Two(u8(0))) }, } }
export(c) fn go(a: u8, c: bool) -> u8 { let v = Sh::Two(a); loan_write(v) { |w| match w { Two(r) => { f(w); read(r) }, No => { u8(0) }, } } }
