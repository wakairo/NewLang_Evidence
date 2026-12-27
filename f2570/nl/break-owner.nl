fn work(n: usize) -> unit {
    match try_allocate_one<u8>() { None => { unit }, Some(w1) => {
        let OneBacking { allocation: a1, raw: raw1 } = w1;
        let m = loop (i = usize(0)) {
            if (i < n) { continue(i + usize(1)); } else { break a1; }
        };
        deallocate(m, raw1)
    } }
}
fn main() -> unit { work(usize(3)) }
