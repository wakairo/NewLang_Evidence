fn store_in(dir: span<read,u8>) -> usize { len(dir) }
export(c) fn reply(nonnull cstr gitdir: span<read,u8>) -> bool {
    store_in(gitdir);
    true
}
