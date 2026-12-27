fn pick(k: usize) -> Array<u8,2> {
    if (k == usize(0)) { let a = Array<u8,2>{u8(40), u8(91)}; a } else { let b = if (k == usize(1)) { Array<u8,2>{u8(41), u8(92)} } else { Array<u8,2>{u8(42), u8(93)} }; b }
}
fn main() -> unit { unit }
