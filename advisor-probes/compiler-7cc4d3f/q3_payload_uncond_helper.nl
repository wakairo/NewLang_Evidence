sum Msg { Num(u8), Empty, }
fn setif(p: ref<write,u8>, c: bool) -> unit { store(p, u8(5)) }
fn upd(m: ref<write,Msg>, c: bool) -> unit { match m { Num(p) => { setif(p, c) }, Empty => { unit }, } }
fn main() -> unit { let a = Msg::Num(u8(1)); let u = loan_write(a) { |w| upd(w, true) }; unit }
