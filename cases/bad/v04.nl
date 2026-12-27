fn divide(s: span<write,u32>, i: usize, j: usize) -> u32 {
    if (i < len(s)) {
        if (j < len(s)) {
            if (read(element(s, i)) != u32(0)) {
                store(element(s, j), u32(0));
                u32(100) / read(element(s, i))
            } else { u32(0) }
        } else { u32(1) }
    } else { u32(2) }
}
fn run(j: usize) -> u32 {
    let a = Array<u32,2>{u32(4), u32(5)};
    loan_write(a) { |w| divide(array_span(w), usize(0), j) }
}
fn main() -> unit {
    let x = run(usize(1));
    assert(x == u32(25));
    let y = run(usize(0));
}
