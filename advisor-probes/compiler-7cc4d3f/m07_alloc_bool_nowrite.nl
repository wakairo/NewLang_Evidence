fn run(x: u8) -> bool {
    match try_allocate_one<u8>() { None => { false }, Some(g) => {
        let OneBacking { allocation, raw } = g; deallocate(allocation, raw); true }, }
}
fn main() -> unit { let a = u8(3); let ok = run(a); unit }
