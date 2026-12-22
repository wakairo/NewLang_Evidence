struct Counter { amount: u8 }
sum Way { Early, Later }
fn trial(k: bool) -> u8 { let c = u8(7); let m = if (k) { Way::Early } else { Way::Later }; let s = loan_write(c) { |h| f(h, m) }; s }
fn f(h: ref<write,u8>, m: Way) -> u8 { match m { Early => { replace(h, u8(2)) }, Later => { replace(h, u8(2)) }, } }
fn main() -> unit { let v = trial(true); assert(v == u8(7)); let w = trial(false); assert(w == u8(7)); unit }
