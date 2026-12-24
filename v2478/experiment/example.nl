struct Item { count: u8, other: Option<ptr<Item>> }

fn bump(e: ptr<Item>, s: ref<read,LifetimeDomain>) -> u8 {
    let w = ref_from_ptr(write, e, s);
    let old = read(w@count);
    if (old >= u8(100)) { return old; } else { unit };
    store(w@count, old + u8(1));
    old
}

fn other_count(e: ptr<Item>, s: ref<read,LifetimeDomain>) -> u8 {
    let r = ref_from_ptr(read, e, s);
    match read(r@other) {
        None => { u8(0) },
        Some(p) => { let q = ref_from_ptr(read, p, s); read(q@count) },
    }
}

fn main() -> unit {
    match try_allocate_one<Item>() {
        None => { unit },
        Some(grant) => {
            let OneBacking { allocation, raw } = grant;
            let own = allocation;
            let life = lifetime_domain();
            let a = loan_read(life) { |s| initialize(into_slot<Item>(raw), Item { count: u8(7), other: Option<ptr<Item>>::None }, s) };
            let old = loan_read(life) { |s| bump(a, s) };
            assert(old == u8(7));
            let none = loan_read(life) { |s| other_count(a, s) };
            assert(none == u8(0));
            let empty = loan_exclusive_read(life) { |ending| destroy(a, ending) };
            deallocate(own, erase_slot<Item>(empty));
            finalize_domain(life);
            unit
        },
    }
}
