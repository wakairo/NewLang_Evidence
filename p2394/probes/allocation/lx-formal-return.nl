struct Counter { amount: u8 }
sum Way { Early, Later }
fn body(h: ref<read,u8>) -> u8 { match try_allocate_one<Counter>() { None => { return read(h); }, Some(second) => { let OneBacking { allocation, raw } = second; deallocate(allocation, raw);read(h) }, } }
fn trial(k: bool) -> u8 { let c = u8(7); let s = loan_read(c) { |h| body(h) }; s }
fn main() -> unit { let v = trial(true); assert(v == u8(7)); let w = trial(false); assert(w == u8(7)); unit }
