fn main() -> unit { unit }
export(c) fn go(p: u8, q: u8, r: u8) -> unit {
    if (p <= q) { unit } else { return unit; };
    if (q <= r) { unit } else { return unit; };
let x0 = p; let x1 = p; let x2 = q; loop (i = u8(0)) { if (i >= u8(9)) { break unit; } else { unit }; let d = r - x0; let t1 = x1; loan_write(x0) { |w| store(w, t1) }; let t2 = x2; loan_write(x1) { |w| store(w, t2) }; continue(i + u8(1)); }; unit }
