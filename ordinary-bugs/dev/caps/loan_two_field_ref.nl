struct S { col: usize, last: usize }
fn step(s: ref<write,S>) -> unit { store(s@last, usize(1)) }
fn main() -> unit { unit }
