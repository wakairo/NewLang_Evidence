extern(c) type Lock;
unchecked extern(c) fn take_lock(l: ref<write,Lock>) -> unit;
unchecked extern(c) fn give_lock(l: ref<write,Lock>) -> unit;
fn a_then_b(a: ref<write,Lock>, b: ref<write,Lock>) -> unit { take_lock(a); take_lock(b); give_lock(b); give_lock(a) }
fn b_then_a(a: ref<write,Lock>, b: ref<write,Lock>) -> unit { take_lock(b); take_lock(a); give_lock(a); give_lock(b) }
fn a_then_wait(a: ref<write,Lock>, b: ref<write,Lock>) -> unit { take_lock(b); take_lock(a); loop (i = u8(0)) { continue(i); } }
export(c) fn go(nonnull a: ref<write,Lock>, nonnull b: ref<write,Lock>) -> unit { a_then_b(a, b); b_then_a(a, b) }
