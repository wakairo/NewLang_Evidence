struct Counter { amount: u8 }
sum Way { Early, Later }
fn trial(k: bool) -> u8 { let c = u8(7); let m = if (k) { Way::Early } else { Way::Later }; match m { Early => { match try_allocate_one<Counter>() { None => { c }, Some(second) => { let OneBacking { allocation, raw } = second; deallocate(allocation, raw);c }, } }, Later => { c }, } }
fn main() -> unit { let v = trial(true); assert(v == u8(7)); let w = trial(false); assert(w == u8(7)); unit }
