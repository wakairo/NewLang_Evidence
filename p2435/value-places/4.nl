sum O { N, V(u8) }
fn f(o: O) -> u8 { let q = o; loan_write(q) { |r| store(r, q) }; match q { N => { u8(0) }, V(k) => { k } } }
fn main() -> unit { let a = f(O::V(u8(5))); assert(a == u8(5)); unit }
