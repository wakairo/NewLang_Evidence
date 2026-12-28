fn put(w: span<write,u8>, used: usize) -> unit {
    let room = if (used <= len(w)) { len(w) - used } else { usize(0) };
    if (room > usize(0)) { store(element(w, used), u8(1)); } else { unit };
}
