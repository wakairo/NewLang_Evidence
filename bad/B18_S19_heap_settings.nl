struct Settings { volume: u8, muted: bool, retries: u32 }

fn louder(s: ref<write,Settings>, by: u8) -> bool {
    let now = read(s@volume);
    if (now <= u8(100) && by <= u8(100) - now) {
        store(s@volume, now + by);
        true
    } else { false }
}

fn use_settings() -> Option<Settings> {
    match try_allocate_one<Settings>() {
        None => { Option<Settings>::None },
        Some(grant) => {
            let OneBacking { allocation, raw } = grant;
            let life = lifetime_domain();
            let place = into_slot<Settings>(raw);
            let p = loan_read(life) { |stable|
                initialize(place, Settings { volume: u8(60), muted: true, retries: u32(3) }, stable)
            };
            let first = loan_read(life) { |stable| louder(ref_from_ptr(write, p, stable), u8(30)) };
            let second = loan_read(life) { |stable| louder(ref_from_ptr(write, p, stable), u8(30)) };
            loan_read(life) { |stable|
                let s = ref_from_ptr(write, p, stable);
                store(s@muted, first && second);
                store(s@retries, u32(5));
            };
            let result = loan_read(life) { |stable| read(ref_from_ptr(read, p, stable)) };
            let empty = loan_exclusive_read(life) { |ending| destroy(p, ending) };
            let late = loan_read(life) { |stable| read(ref_from_ptr(read, p, stable)) };
            finalize_domain(life);
            deallocate(allocation, erase_slot<Settings>(empty));
            Option<Settings>::Some(result)
        },
    }
}

fn main() -> unit {
    match use_settings() {
        None => { assert(false); },
        Some(s) => {
            assert(s@volume == u8(90));
            assert(!s@muted);
            assert(s@retries == u32(5));
        },
    }
}
