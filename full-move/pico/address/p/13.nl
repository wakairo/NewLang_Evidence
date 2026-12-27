// 13 span carried by a loop
fn f(b: span<read,u8>) -> usize {
    loop (rest = b) {
        if (len(rest) == usize(0)) { return usize(0); } else { continue(subspan(rest, usize(1), len(rest) - usize(1))); }
    }
}
fn main() -> unit { unit }
