fn run(a: u8) -> u8 {
    match try_allocate_one<u8>() { None => { u8(255) }, Some(g) => {
        let OneBacking { allocation, raw } = g;
        if (a < u8(10)) { deallocate(allocation, raw); return u8(1); } else { unit };
        if (a < u8(20)) { deallocate(allocation, raw); return u8(2); } else { unit };
        deallocate(allocation, raw); u8(0) }, }
}
fn main() -> unit { let x = run(u8(5)); let y = run(u8(15)); let z = run(u8(25)); unit }
