export(c) fn follow(nonnull links: span<read,usize>, nonnull seen: span<write,usize>, nonnull data: span<read,u8>) -> u8 {
    if (usize(0) < len(links)) { } else { return u8(0); };
    if (usize(0) < len(seen)) { } else { return u8(0); };
    if (read(element(links, usize(0))) < len(data)) {
        store(element(seen, usize(0)), usize(1000));
        let at = read(element(links, usize(0)));
        read(element(data, at))
    } else { u8(0) }
}
