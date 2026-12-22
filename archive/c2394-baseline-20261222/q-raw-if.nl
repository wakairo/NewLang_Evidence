struct Counter { amount: u8 }
fn trial(early: bool) -> u8 {
    match try_allocate_one<Counter>() {
        None => { u8(0) },
        Some(grant) => {
            let OneBacking { allocation, raw } = grant;
            if (early) { deallocate(allocation, raw); return u8(5); } else { unit };
            deallocate(allocation, raw);
            u8(7)
        },
    }
}
fn main() -> unit { let a = trial(true); assert(a == u8(5)); let b = trial(false); assert(b == u8(7)); unit }
