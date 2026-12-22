struct Counter { amount: u8 }
sum Way { Early, Later }
fn body(h: ref<write,u8>) -> u8 { match try_allocate_one<Counter>() { None => { replace(h, u8(9)) }, Some(second) => { let OneBacking { allocation, raw } = second; deallocate(allocation, raw);replace(h, u8(9)) }, } }
fn trial(k: bool) -> u8 { let c = u8(7); let s = loan_write(c) { |h| body(h) }; assert(c == u8(9)); s }
fn main() -> unit { let v = trial(true); assert(v == u8(7)); let w = trial(false); assert(w == u8(7)); unit }
