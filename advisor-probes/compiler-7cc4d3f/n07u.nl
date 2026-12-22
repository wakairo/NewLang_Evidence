fn run(a: u8) -> unit {
    match try_allocate_one<u8>() { None => { unit }, Some(g) => {
        let OneBacking { allocation, raw } = g;
        if (a < u8(10)) { deallocate(allocation, raw); return unit; } else { unit };
        if (a < u8(20)) { deallocate(allocation, raw); return unit; } else { unit };
        deallocate(allocation, raw); unit }, }
}
fn main() -> unit { run(u8(5)); run(u8(15)); run(u8(25)) }
