// 31 place of a in b, tested against b (wrong input, in range)
fn find(s: span<read,u8>, x: u8) -> usize {
    loop (i = usize(0)) { if (i < len(s)) { if (read(element(s, i)) == x) { return i; } else { continue(i + usize(1)); } } else { return i; } }
}
fn f(a: span<read,u8>, b: span<read,u8>) -> u8 {
    let at = find(a, u8(58));
    if (at < len(b)) { read(element(b, at)) } else { u8(0) }
}
fn main() -> unit { unit }
