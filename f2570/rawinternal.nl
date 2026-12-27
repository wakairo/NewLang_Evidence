struct Counter { amount: u32 }
fn work(k: usize) -> unit {
    match try_allocate_one<Counter>() {
        None => { unit },
        Some(grant) => {
            let OneBacking { allocation, raw } = grant;
            let j = k % usize(2);
            loan_read(raw) { |s|
                if (j < usize(4)) { unit }
                else { copy_raw_bytes(s, usize(1), s, usize(1), j); unit } };
            deallocate(allocation, raw);
            unit
        },
    }
}
fn main() -> unit { work(usize(3)) }
