struct Counter { amount: u8 }
sum Way { Early, Later }
fn trial(k: bool) -> u8 { let c = Way::Later; let seen = loan_read(c) { |h| match try_allocate_one<Counter>() { None => { match h { Early => { u8(1) }, Later => { u8(7) }, } }, Some(second) => { let OneBacking { allocation, raw } = second; deallocate(allocation, raw);match h { Early => { u8(1) }, Later => { u8(7) }, } }, } }; seen }
fn main() -> unit { let v = trial(true); assert(v == u8(7)); let w = trial(false); assert(w == u8(7)); unit }
