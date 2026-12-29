sum Permit { Absent, Ready(LifetimeDomain), }

fn finish_permit(t: Permit) -> unit {
    match t {
        Absent => { return unit; },
        Ready(scope) => { finalize_domain(scope); return unit; },
    }
}

fn main() -> unit {
    match try_allocate_one<u8>() {
        None => { finish_permit(Permit::Absent) },
        Some(grant) => {
            let OneBacking { allocation, raw } = grant;
            let slot = into_slot<u8>(raw);
            let spare = lifetime_domain();
            let life = lifetime_domain();
            let pointer = loan_read(life) { |stable| initialize(slot, u8(1), stable) };
            finish_permit(Permit::Ready(life));
            let vacant = loan_exclusive_read(life) { |ending| destroy(pointer, ending) };
            let full = erase_slot<u8>(vacant);
            finish_permit(Permit::Ready(spare));
            deallocate(allocation, full)
        },
    }
}
