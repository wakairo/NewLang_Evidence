struct Entry { pack: usize, live: bool }
fn cached(e: ref<read,Entry>, pack: usize) -> bool {
    if (read(e@live)) { read(e@pack) == pack } else { false }
}
fn close_pack(e: ref<write,Entry>, pack: usize) -> unit {
    if (cached(e, pack)) { store(e@live, false) } else { unit }
}
fn main() -> unit {
    let e = Entry { pack: usize(8), live: true };
    loan_write(e) { |x| close_pack(x, usize(8)) };
    let r = loan_read(e) { |x| cached(x, usize(8)) };
    unit
}
