struct Cursor { at: usize, wrote: usize }

fn append_twice(out: span<write,u8>, cur: ref<write,Cursor>, x: u8) -> bool {
    let first = read(cur@at);
    if (first < len(out)) {
        store(element(out, first), x);
        store(cur@at, first + usize(1));
        let second = read(cur@at);
        store(element(out, second), x);
        store(cur@at, first);
        true
    } else {
        false
    }
}
