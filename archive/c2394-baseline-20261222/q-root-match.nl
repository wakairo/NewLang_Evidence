sum Way { Early, Later }
struct Counter { amount: u8 }
fn trial(early: Way) -> u8 {
    match try_allocate_one<Counter>() {
        None => { u8(0) },
        Some(first) => {
            let OneBacking { allocation, raw } = first;
            let e1 = into_slot<Counter>(raw);
            let life = lifetime_domain();
            let p = loan_read(life) { |stable| initialize(e1, Counter { amount: u8(7) }, stable) };
            let seen = loan_read(life) { |stable| read(ref_from_ptr(read, p, stable)) };
            match early { Early => {
                let x = loan_exclusive_read(life) { |ending| destroy(p, ending) };
                let f = erase_slot<Counter>(x);
                finalize_domain(life);
                deallocate(allocation, f);
                return u8(5);
            }, Later => { unit }, };
            let x = loan_exclusive_read(life) { |ending| destroy(p, ending) };
            let f = erase_slot<Counter>(x);
            finalize_domain(life);
            deallocate(allocation, f);
            seen@amount
        },
    }
}
fn main() -> unit { let a = trial(Way::Early); assert(a == u8(5)); let b = trial(Way::Later); assert(b == u8(7)); unit }
