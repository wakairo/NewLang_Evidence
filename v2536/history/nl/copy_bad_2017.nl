// 参考（今の整えた形ではCに残る）。81d318fa の最後の写し：if(size < total) と、逆に書いた
export(c) fn give(nonnull to: span<write,u8>, nonnull all: span<read,u8>, total: usize) -> usize {
    let size = len(to);
    if (total >= len(all)) { return usize(0); } else { unit };
    if (size < total) { copy_elements(subspan(to, usize(0), total + usize(1)), subspan(all, usize(0), total + usize(1))) }
    else {
        if (size == usize(0)) { return usize(0); } else { unit };
        let n = size - usize(1);
        copy_elements(subspan(to, usize(0), n), subspan(all, usize(0), n)); store(element(to, n), u8(0));
    };
    total
}
