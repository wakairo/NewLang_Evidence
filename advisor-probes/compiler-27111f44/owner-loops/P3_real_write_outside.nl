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
            loop (i = usize(0)) {
                if (i < usize(3)) { loan_read(life0) { |st| let w = ref_from_ptr(write, p, st); store(w@key, u8(9)); unit }; continue(i + usize(1)); }
                else { break unit; }
            };
            let vacant = loan_exclusive_read(life0) { |ending| destroy(p, ending) };
            let raw2 = erase_slot<Node>(vacant);
            finalize_domain(life0);
            deallocate(allocation, raw2)
        },
    }
}
