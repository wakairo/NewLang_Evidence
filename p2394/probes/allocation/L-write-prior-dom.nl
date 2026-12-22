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
            let gg = match try_allocate_one<Counter>() { None => { loan_read(life1) { |s| replace(ref_from_ptr(write, p1, s), Counter { amount: u8(7) }) } }, Some(second) => { let OneBacking { allocation, raw } = second; deallocate(allocation, raw);loan_read(life1) { |s| replace(ref_from_ptr(write, p1, s), Counter { amount: u8(7) }) } }, };
            let seen = loan_read(life1) { |stable|
                read(ref_from_ptr(read, p1, stable))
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
