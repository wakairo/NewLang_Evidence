fn invalid() -> usize {
    loop (i = usize(0), carry = usize(0)) {
        if (i < usize(1)) { continue(i + usize(1), usize(2)); }
        else { break usize(1) - carry; }
    }
}
fn main() -> unit { let a = invalid(); }
