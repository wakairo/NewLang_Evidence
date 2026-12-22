sum Msg { Num(u8), Empty, }
fn upd(m: ref<write,Msg>, c: bool) -> unit { match m { Num(p) => { if (c) { store(p, u8(5)) } else { store(p, u8(6)) } }, Empty => { unit }, } }
fn main() -> unit { let a = Msg::Num(u8(1)); let u = loan_write(a) { |w| upd(w, true) }; unit }
