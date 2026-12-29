fn main() -> unit {
    match try_allocate_one<Array<u8,8>>() {
        None => { unit },
        Some(grant) => {
            let OneBacking { allocation, raw } = grant;
            let size = loan_read(raw) { |s| storage_len(s) };
            loan_read(raw) { |s|
                storage_write_byte(s, usize(0), byte(u8(11)));
                storage_write_byte(s, usize(1), byte(u8(22)));
                storage_write_byte(s, usize(2), byte(u8(33)));
                storage_write_byte(s, usize(3), byte(u8(44)));
                copy_raw_bytes(s, usize(2), s, usize(0), usize(4));
            };
            let second = loan_read(raw) { |s| u8(storage_read_byte(s, usize(1))) };
            let third = loan_read(raw) { |s| u8(storage_read_byte(s, usize(2))) };
            let sixth = loan_read(raw) { |s| u8(storage_read_byte(s, usize(8))) };
            deallocate(allocation, raw);
            assert(size == usize(8));
            assert(second == u8(22));
            assert(third == u8(11));
            assert(sixth == u8(44));
        },
    }
}
