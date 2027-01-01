fn main() -> unit { unit }
export(c) fn go(p: u8, q: u8) -> u8 {
    if (p <= q) { unit } else { return u8(0); };
    let l0 = p; let h0 = q;
    let l1 = p; let h1 = q;
    let l2 = q; let h2 = p;
    loop (i = u8(0)) {
        if (i >= u8(3)) { break h0 - l0; } else { unit };
        let d = h0 - l0;
        let t0 = l1; loan_write(l0) { |w| store(w, t0) };
        let t1 = h1; loan_write(h0) { |w| store(w, t1) };
        let t2 = l2; loan_write(l1) { |w| store(w, t2) };
        let t3 = h2; loan_write(h1) { |w| store(w, t3) };
        continue(i + u8(1));
    }
}
