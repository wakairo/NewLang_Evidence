struct Node { key: u8 }
struct Owner { original: ptr<Node>, capacity: Allocation, life: LifetimeDomain, n: usize }
fn main() -> unit {
    match try_allocate_one<Node>() {
        None => { unit },
        Some(first) => {
            let OneBacking { allocation, raw } = first;
            let slot = into_slot<Node>(raw);
            let life0 = lifetime_domain();
            let p = loan_read(life0) { |stable| initialize(slot, Node { key: u8(17) }, stable) };
            let final = loop (s = Owner { original: p, capacity: allocation, life: life0, n: usize(0) }, i = usize(0)) {
                if (i < usize(3)) { let original = s@original; loan_read(s@life) { |st| let w = ref_from_ptr(write, original, st); store(w@key, u8(9)); unit }; continue(s, i + usize(1)); }
                else { break s; }
            };
            let Owner { original, capacity, life, n } = final;
            let vacant = loan_exclusive_read(life) { |ending| destroy(original, ending) };
            let raw2 = erase_slot<Node>(vacant);
            finalize_domain(life);
            deallocate(capacity, raw2)
        },
    }
}
