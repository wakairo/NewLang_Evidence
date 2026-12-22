sum Msg { Num(u8), Empty, }
fn f(m: ref<write,Msg>) -> u8 { match m { Num(p) => { let o = replace(m, Msg::Empty); read(p) }, Empty => { u8(0) }, } }
fn main() -> unit { let a = Msg::Num(u8(1)); let o = loan_write(a) { |w| f(w) }; unit }
