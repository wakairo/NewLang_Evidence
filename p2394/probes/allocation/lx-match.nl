struct Counter { amount: u8 }
sum Way { Early, Later }
fn trial(k: bool) -> u8 { let c = u8(7); let m = if (k) { Way::Early } else { Way::Later }; let s = loan_read(c) { |h| match m { Early => { read(h) }, Later => { read(h) }, } }; s }
fn main() -> unit { let v = trial(true); assert(v == u8(7)); let w = trial(false); assert(w == u8(7)); unit }
