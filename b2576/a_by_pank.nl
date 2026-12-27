struct Pair { x: u32, y: u32 }
export(c) fn work(k: usize, v: u8) -> u8 {
    match try_allocate_one<Pair>() { None => { u8(0) }, Some(one) => {
        let OneBacking { allocation, raw } = one;
        let out = match try_allocate_one<Pair>() { None => { u8(1) }, Some(other) => {
            let OneBacking { allocation: allocation2, raw: raw2 } = other;
            let got = loan_read(raw) { |s| loan_read(raw2) { |d|
                let last = loop (i = usize(0)) { if (i < storage_len(s)) { storage_write_byte(s, i, byte(v)); storage_write_byte(d, i, byte(v)); continue(i + usize(1)); } else { break i; } };
                storage_write_byte(s, usize(0), byte(v)); storage_write_byte(s, usize(1), byte(v)); storage_write_byte(s, usize(2), byte(v)); storage_write_byte(s, usize(3), byte(v));
                if (k < usize(3)) { copy_raw_bytes(d, usize(0), s, usize(0), usize(4)); copy_raw_bytes(d, usize(4), s, usize(0), usize(4)); copy_raw_bytes(d, k, s, usize(0), usize(4)); copy_raw_bytes(d, usize(1), d, usize(0), usize(7)); let g = storage_read_byte(d, k + usize(1)); u8(g) } else { u8(9) }
            } };
            deallocate(allocation2, raw2); got }, };
        deallocate(allocation, raw); out }, }
}
