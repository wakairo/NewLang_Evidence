export(c) fn f(nonnull a: span<read,u8>, nonnull m: ref<write,usize>) -> usize {

 if (read(m) <= len(a)) { loop (i = usize(0)) { if (i < read(m)) { store(m, usize(100)); let x = read(element(a, i)); continue(i + usize(1)); } else { return i; } } } else { usize(0) }
}
fn main() -> unit { unit }
