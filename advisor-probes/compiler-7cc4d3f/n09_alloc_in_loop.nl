fn run(n: usize) -> unit {
    loop (i = usize(0)) { if (i < n) {
        match try_allocate_one<u8>() { None => { break unit; }, Some(g) => { let OneBacking { allocation, raw } = g; deallocate(allocation, raw); continue(i + usize(1)); }, }
    } else { break unit; } }
}
fn main() -> unit { run(usize(3)) }
