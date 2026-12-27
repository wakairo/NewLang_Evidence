struct Counter { amount: u32 }
fn work(k: usize, m: usize) -> unit {
    if (k < usize(4)) { unit } else { return unit; };
    match try_allocate_one<Counter>() {
        None => { unit },
        Some(grant) => {
            let OneBacking { allocation, raw } = grant;
            loan_read(raw) { |s|
                storage_write_byte(s, k, byte(u8(7)));
                if (k == m) { let v = storage_read_byte(s, k); unit } else { unit } };
            deallocate(allocation, raw);
            unit
        },
    }
}
fn main() -> unit { work(usize(0), usize(1)) }
