extern(c) type S;
fn g(s: ref<write,S>) -> unit { let x = read(s); }
