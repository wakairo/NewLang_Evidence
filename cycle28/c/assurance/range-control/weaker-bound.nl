fn sample(xs: span<read,u8>, i: usize) -> u8 {
    if (i <= len(xs)) { read(element(xs, i)) } else { u8(0) }
}
fn independent() -> u8 { u8(7) }
fn main() -> unit { let n = independent(); unit }
