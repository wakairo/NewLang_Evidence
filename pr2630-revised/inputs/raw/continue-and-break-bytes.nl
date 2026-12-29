struct Block { token: u64 }
struct Count { progress: usize, epoch: LifetimeDomain }
fn main() -> unit {
    match try_allocate_one<Block>() {
        None => { unit },
        Some(grant) => {
            let OneBacking { allocation, raw } = grant;
            loan_read(raw) { |s| storage_write_byte(s, usize(0), byte(u8(19))); unit };
            let starting = Count { progress: usize(0), epoch: lifetime_domain() };
            let final = loop (state = starting) {
                let Count { progress, epoch } = state;
                if (progress < usize(4)) {
                    loan_read(raw) { |s|
                        storage_write_byte(s, usize(0), byte(u8(37)));
                        unit
                    };
                    let next = Count { progress: progress + usize(1), epoch: epoch };
                    continue(next);
                } else {
                    loan_read(raw) { |s|
                        storage_write_byte(s, usize(1), byte(u8(91)));
                        unit
                    };
                    break Count { progress: progress, epoch: epoch };
                }
            };
            let after_continue = loan_read(raw) { |s| u8(storage_read_byte(s, usize(0))) };
            let after_break = loan_read(raw) { |s| u8(storage_read_byte(s, usize(1))) };
            assert(after_continue == u8(37) && after_break == u8(91));
            deallocate(allocation, raw);
            let Count { progress: steps, epoch: finish } = final;
            assert(steps == usize(4));
            finalize_domain(finish)
        },
    }
}
