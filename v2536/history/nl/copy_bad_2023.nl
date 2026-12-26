// 参考（Cに残る）。ff74cef5 の最後の写し：if(size && size < backends_len) と、逆に書いた
export(c) fn give(nonnull to: span<write,u8>, nonnull all: span<read,u8>) -> unit {
    let n = len(all);
    let size = len(to);
    if (size > usize(0)) { if (size < n) { copy_elements(subspan(to, usize(0), n), all) } else { store(element(to, usize(0)), u8(0)) } } else { store(element(to, usize(0)), u8(0)) }
}
