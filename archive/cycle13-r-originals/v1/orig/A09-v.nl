fn copy_prefix(dst: span<write,u8>, src: span<read,u8>) -> usize {
    let room = len(dst);
    let want = len(src);
    if (want <= room) {
        copy_elements(dst, src);
        want
    } else {
        copy_elements(dst, subspan(src, usize(0), room));
        room
    }
}
