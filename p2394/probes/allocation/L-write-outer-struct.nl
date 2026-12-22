struct Counter { amount: u8 }
sum Way { Early, Later }
fn trial(k: bool) -> u8 { let c = Counter { amount: u8(7) }; let s = match try_allocate_one<Counter>() { None => { let o = loan_write(c@amount) { |h| replace(h, u8(9)) }; o }, Some(second) => { let OneBacking { allocation, raw } = second; deallocate(allocation, raw);let o = loan_write(c@amount) { |h| replace(h, u8(9)) }; o }, }; assert(c@amount == u8(9)); s }
fn main() -> unit { let v = trial(true); assert(v == u8(7)); let w = trial(false); assert(w == u8(7)); unit }
