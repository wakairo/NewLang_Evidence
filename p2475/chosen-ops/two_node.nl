struct Item { next: Option<ptr<Item>>, value: u8 }
// A pointer chosen at run time is written, and then each original is read.
fn choose(pick: bool, left: ptr<Item>, right: ptr<Item>) -> ptr<Item> {
    if (pick) { left } else { right }
}

fn put(target: ptr<Item>, value: u8, stable: ref<read,LifetimeDomain>) -> unit {
    let place = ref_from_ptr(write, target, stable);
    let old = replace(place@value, value);
    unit
}

fn get(target: ptr<Item>, stable: ref<read,LifetimeDomain>) -> u8 {
    let place = ref_from_ptr(read, target, stable);
    read(place@value)
}

fn chance() -> bool {
    match try_allocate_one<bool>() {
        None => { false },
        Some(bundle) => {
            let OneBacking { allocation, raw } = bundle;
            deallocate(allocation, raw);
            true
        },
    }
}

fn main() -> unit {
    let pick = chance();
    match try_allocate_one<Item>() {
        None => { unit },
        Some(first) => {
            let shared = lifetime_domain();
            let OneBacking { allocation, raw } = first;
            let left_allocation = allocation;
            let left_slot = into_slot<Item>(raw);
            let left = loan_read(shared) { |stable| initialize(left_slot, Item { next: Option<ptr<Item>>::None, value: u8(3) }, stable) };
            match try_allocate_one<Item>() {
                None => { unit },
                Some(second) => {
                    let OneBacking { allocation, raw } = second;
                    let right_slot = into_slot<Item>(raw);
                    let right = loan_read(shared) { |stable| initialize(right_slot, Item { next: Option<ptr<Item>>::None, value: u8(5) }, stable) };
                    let chosen = choose(pick, left, right);
                    let e = loan_read(shared) { |s2| let r = ref_from_ptr(write, chosen, s2); let q = ref_from_ptr(write, left, s2); let a = replace(r@value, u8(9)); replace(q@value, u8(8)) };
                    let left_seen = loan_read(shared) { |stable| get(left, stable) };
                    let right_seen = loan_read(shared) { |stable| get(right, stable) };
                    let left_expected = if (pick) { u8(9) } else { u8(3) };
                    let right_expected = if (pick) { u8(5) } else { u8(9) };
                    assert(left_seen == left_expected);
                    assert(right_seen == right_expected);
                    let right_empty = loan_exclusive_read(shared) { |ending| destroy(right, ending) };
                    deallocate(allocation, erase_slot<Item>(right_empty));
                    unit
                },
            };
            let left_empty = loan_exclusive_read(shared) { |ending| destroy(left, ending) };
            deallocate(left_allocation, erase_slot<Item>(left_empty));
            finalize_domain(shared);
            unit
        },
    }
}
