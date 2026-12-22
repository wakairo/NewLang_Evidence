fn run(c: bool) -> unit {
    match try_allocate_one<u8>() { None => { unit }, Some(g) => {
        let OneBacking { allocation, raw } = g;
        if (c) { deallocate(allocation, raw) } else { deallocate(allocation, raw) } }, }
}
fn main() -> unit { run(true); run(false) }
