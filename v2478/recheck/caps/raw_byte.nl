fn main() -> unit {
    match try_allocate_one<u32>() {
        None => { unit },
        Some(g) => {
            let OneBacking { allocation, raw } = g;
            loan_read(raw) { |s| storage_write_byte(s, usize(0), byte(u8(7))) };
            let b = loan_read(raw) { |s| storage_read_byte(s, usize(0)) };
            let n = u8(b);
            assert(n == u8(7));
            deallocate(allocation, raw);
            unit
        },
    }
}
