struct Reading { level: u16, good: bool }
fn main() -> unit {
    match try_allocate_one<Reading>() {
        None => { unit },
        Some(grant) => {
            let OneBacking { allocation, raw } = grant;
            let life = lifetime_domain();
            let empty = into_slot<Reading>(raw);
            let p = loan_read(life) { |st| initialize(empty, Reading { level: u16(512), good: true }, st) };
            let full = loan_exclusive_read(life) { |ending|
                let (value, vacant) = take(p, ending);
                assert(value@level == u16(512));
                assert(value@good);
                erase_slot<Reading>(vacant)
            };
            finalize_domain(life);
            deallocate(allocation, full)
        },
    }
}
