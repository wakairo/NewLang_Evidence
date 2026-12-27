fn f(x: usize) -> usize {
    if (x < usize(8)) {
        let a = x / usize(2);
        let b = loop (i = usize(0)) { if (i < a) { continue(i + usize(1)); } else { break i; } };
        usize(3) - b
    } else { usize(4) }
}
fn main() -> unit { f(usize(8)); unit }
