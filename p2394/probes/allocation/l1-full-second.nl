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
                match try_allocate_one<Counter>() { None => { read(ref_from_ptr(read, p1, stable)) }, Some(second) => { let OneBacking { allocation, raw } = second; let e2 = into_slot<Counter>(raw); let life2 = lifetime_domain();
 let p2 = loan_read(life2) { |s2| initialize(e2, Counter { amount: u8(9) }, s2) };
 let both = loan_read(life2) { |s2| let a = read(ref_from_ptr(read, p1, stable)); let b = read(ref_from_ptr(read, p2, s2)); assert(b@amount == u8(9)); a };
 let x2 = loan_exclusive_read(life2) { |ending| destroy(p2, ending) }; let f2 = erase_slot<Counter>(x2); finalize_domain(life2); deallocate(allocation, f2); both }, }
            };
            
            let x1 = loan_exclusive_read(life1) { |ending| destroy(p1, ending) };
            let f1 = erase_slot<Counter>(x1);
            finalize_domain(life1);
            deallocate(a1, f1);
            seen@amount
        },
    }
}
fn main() -> unit { let v = trial(true); assert(v == u8(7)); let w = trial(false); assert(w == u8(7)); unit }
