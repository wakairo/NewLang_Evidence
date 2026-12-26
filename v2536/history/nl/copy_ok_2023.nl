// 参考（Cに残る）。e251e858 で直した後
export(c) fn give(nonnull to: span<write,u8>, nonnull all: span<read,u8>) -> unit {
    let n = len(all);
    let size = len(to);
    if (size > usize(0)) { if (n < size) { copy_elements(subspan(to, usize(0), n), all); store(element(to, n), u8(0)) } else { store(element(to, usize(0)), u8(0)) } } else { unit }
}
