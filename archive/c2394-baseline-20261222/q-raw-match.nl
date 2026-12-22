sum Way { Early, Later }
struct Counter { amount: u8 }
fn trial(early: Way) -> u8 {
    match try_allocate_one<Counter>() {
        None => { u8(0) },
        Some(grant) => {
            let OneBacking { allocation, raw } = grant;
            match early { Early => { deallocate(allocation, raw); return u8(5); }, Later => { unit }, };
            deallocate(allocation, raw);
            u8(7)
        },
    }
}
fn main() -> unit { let a = trial(Way::Early); assert(a == u8(5)); let b = trial(Way::Later); assert(b == u8(7)); unit }
