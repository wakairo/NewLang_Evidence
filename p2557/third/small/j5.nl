fn pick(k: usize) -> Array<u8,2> {
    if (k == usize(0)) { return Array<u8,2>{u8(40), u8(91)}; } else { unit };
    if (k == usize(1)) { return Array<u8,2>{u8(41), u8(91)}; } else { unit };
    Array<u8,2>{u8(41), u8(92)}
}
fn main() -> unit { unit }
