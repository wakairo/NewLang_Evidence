sum Msg { Num(u8), Empty, }
fn main() -> unit { let a = u8(1); let m = Msg::Empty;
 let u = loan_write(a) { |w| match m { Num(p) => { store(w, p) }, Empty => { unit }, } }; assert(a == u8(1)); unit }
