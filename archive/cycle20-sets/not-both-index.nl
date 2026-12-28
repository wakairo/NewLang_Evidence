fn pick(s: span<read,u8>, t: span<read,u8>, i: usize, j: usize) -> u8 {
    if (i >= len(s) && j >= len(t)) { return u8(0); } else { unit };
    if (i < len(s)) { read(element(s, i)) } else { read(element(t, j)) }
}
