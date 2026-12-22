struct Counter { amount: u8 }
sum Way { Early, Later }
fn trial(k: bool) -> u8 {
    match try_allocate_one<Counter>() {
        None => { u8(0) },
        Some(first) => {
            let OneBacking { allocation, raw } = first; let a1 = allocation; let r1 = raw;
            let e1 = into_slot<Counter>(r1);
            let life1 = lifetime_domain();
            let p1 = loan_read(life1) { |stable| initialize(e1, Counter { amount: u8(7) }, stable) };
            
            let seen = loan_read(life1) { |stable|
                match try_allocate_one<Counter>() { None => { let q = read(ref_from_ptr(read, p1, stable)); assert(q@amount == u8(7)); unit }, Some(second) => { let q = read(ref_from_ptr(read, p1, stable)); let OneBacking { allocation, raw } = second; deallocate(allocation, raw); assert(q@amount == u8(7)); unit }, }
            };
            
            let x1 = loan_exclusive_read(life1) { |ending| destroy(p1, ending) };
            let f1 = erase_slot<Counter>(x1);
            finalize_domain(life1);
            deallocate(a1, f1);
            u8(7)
        },
    }
}
fn main() -> unit { let v = trial(true); assert(v == u8(7)); let w = trial(false); assert(w == u8(7)); unit }
