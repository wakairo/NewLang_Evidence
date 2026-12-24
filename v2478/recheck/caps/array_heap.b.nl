fn main() -> unit {
    match try_allocate_one<Array<u8,4> >() {
        None => { unit },
        Some(g) => {
            let OneBacking { allocation, raw } = g;
            let d = lifetime_domain();
            let p = loan_read(d) { |l| initialize(into_slot<Array<u8,4> >(raw), Array<u8,4>{u8(1), u8(2), u8(3), u8(4)}, l) };
            let x = loan_read(d) { |l| let s = array_span(ref_from_ptr(read, p, l)); read(element(s, usize(1))) };
            assert(x == u8(2));
            let e = loan_exclusive_read(d) { |z| destroy(p, z) };
            deallocate(allocation, erase_slot<Array<u8,4> >(e));
            finalize_domain(d);
            unit
        },
    }
}
