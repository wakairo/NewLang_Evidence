fn f(n: usize, m: usize) -> usize {
    loop (i = usize(0), s = usize(0)) {
        if (i < n) {
            let got = loop (j = usize(0), a = s) {
                if (j < m) { if (a > usize(1000)) { return a; } else { unit }; continue(j + usize(1), a + usize(1)); } else { break a; }
            };
            continue(i + usize(1), got);
        } else { return s; }
    }
}
fn main() -> unit { let a = f(usize(3), usize(4)); assert(a == usize(12)); unit }
