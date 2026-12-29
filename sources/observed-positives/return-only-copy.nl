fn calc() -> usize {
    loop (n = usize(0)) {
        if (n < usize(2)) { continue(n + usize(1)); }
        else { return usize(132); }
    }
}
fn main() -> unit { let returned = calc(); assert(returned == usize(132)); }
