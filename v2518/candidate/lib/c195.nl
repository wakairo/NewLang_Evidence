fn store_in(dir: span<read,u8>) -> usize { len(dir) }
export(c) fn reply(cstr gitdir: Option<span<read,u8>>) -> bool {
    match gitdir {
        None => { return false; },
        Some(dir) => { store_in(dir); unit },
    };
    true
}
