fn skip_cr(b: span<read,u8>, from: usize) -> Step {
    if (from >= len(b)) { return Step::Partial; } else { unit };
    if (read(element(b, from)) != u8(13)) { return Step::At(from); } else { unit };
    skip_cr(b, from + usize(1))
}
