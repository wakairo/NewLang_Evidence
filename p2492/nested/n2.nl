fn f(n: usize, m: usize) -> usize {
    let t = usize(0);
    loop (i = usize(0)) {
        if (i < n) {
            loop (j = usize(0)) { if (j < m) { let x = t; if (x > usize(100)) { return x; } else { unit }; loan_write(t) { |r| store(r, x + usize(1)) }; continue(j + usize(1)); } else { break unit; } };
            continue(i + usize(1));
        } else { return t; }
    }
}
fn main() -> unit { let a = f(usize(3), usize(4)); assert(a == usize(12)); unit }
