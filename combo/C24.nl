extern(c) type Handle;
fn touch(h: ref<write,Handle>, times: usize) -> usize { times }
fn look(h: ref<read,Handle>, times: usize) -> usize { times }
fn both(h: ref<write,Handle>, times: usize) -> usize {
    let a = touch(h, times);
    let b = look(h, times);
    if (a == b) { a } else { usize(0) }
}
export(c) fn idle(nonnull h: ref<write,Handle>, x: u8) -> usize {
    both(h, usize(x))
}
export(c) fn nothing(nonnull h: ref<read,Handle>) -> unit { unit }
