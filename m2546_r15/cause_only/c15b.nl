fn add_cap(a: usize, b: usize) -> usize {
    if (a <= usize(1000000)) {
        if (b <= usize(1000000)) { a + b } else { usize(999999999) }
    } else { usize(999999999) }
}
fn main() -> unit { let a = Option<u8>::Some(u8(1)); let p = loan_write(a) { |w| bump(w) }; unit }
fn bump(e: ref<write,Option<u8>>) -> usize {
    match e {
        None => { usize(1) },
        Some(v) => {
            let old = read(v);
            store(v, u8(9));
            usize(old)
        },
    }
}
