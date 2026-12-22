struct Counter { amount: u8 }
sum Way { Early, Later }
fn trial(k: bool) -> u8 { let c = Counter { amount: u8(7) }; match try_allocate_one<Counter>() { None => { loan_read(c) { |h| read(h@amount) } }, Some(second) => { let OneBacking { allocation, raw } = second; deallocate(allocation, raw);loan_read(c) { |h| read(h@amount) } }, } }
fn main() -> unit { let v = trial(true); assert(v == u8(7)); let w = trial(false); assert(w == u8(7)); unit }
