fn invalid() -> usize {
    loop (i = usize(0)) {
        if (i < usize(3)) { continue(i - usize(1)); } else { break i; }
    }
}
fn main() -> unit { let a = invalid(); }
