fn f(s: span<read,u8>, m: usize, j: usize) -> u8 {
    let n = len(s); if (m >= n) { return u8(0); } else { unit };
        if (j <= m) { let k = if (j < m) { j + usize(1) } else { j }; read(element(s, k)) } else { u8(0) }
}
fn main() -> unit { unit }
