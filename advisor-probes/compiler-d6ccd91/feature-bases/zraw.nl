struct Four { amount: u32 }
export(c) fn raw_go(nonnull i: span<read,u8>, nonnull o: span<write,u8>, k: usize) -> i64 {
    match try_allocate_one<Four>() {
        None => { i64(-1) },
        Some(grant) => {
            let OneBacking { allocation, raw } = grant;
            let got = loan_read(raw) { |s|
                storage_write_byte(s, usize(0), byte(u8(1)));
                storage_write_byte(s, usize(1), byte(u8(2)));
                if (k < usize(2)) {
                    storage_write_byte(s, usize(2), byte(u8(3)));
                    copy_raw_bytes(s, usize(3), s, k, usize(1));
                    if (k < len(o)) { let v = storage_read_byte(s, usize(3)); store(element(o, k), u8(v)); usize(4) } else { usize(3) }
                } else {
                    copy_raw_bytes(s, usize(2), s, usize(0), usize(2));
                    let j = k % usize(4);
                    let v = storage_read_byte(s, j);
                    if (usize(0) < len(o)) { store(element(o, usize(0)), u8(v)); unit } else { unit };
                    j
                }
            };
            deallocate(allocation, raw);
            i64(got)
        },
    }
}
