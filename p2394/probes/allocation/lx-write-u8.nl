struct Counter { amount: u8 }
sum Way { Early, Later }
fn trial(k: bool) -> u8 { let c = u8(7); let seen = loan_write(c) { |h| match try_allocate_one<Counter>() { None => { replace(h, u8(9)) }, Some(second) => { let OneBacking { allocation, raw } = second; deallocate(allocation, raw);replace(h, u8(9)) }, } }; assert(c == u8(9)); seen }
fn main() -> unit { let v = trial(true); assert(v == u8(7)); let w = trial(false); assert(w == u8(7)); unit }
