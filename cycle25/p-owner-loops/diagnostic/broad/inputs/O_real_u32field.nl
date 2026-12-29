struct Node { key: u8 }
struct Owner { original: ptr<Node>, capacity: Allocation, life: LifetimeDomain, n: usize, m: u32 }
fn main() -> unit {
    match try_allocate_one<Node>() {
        None => { unit },
        Some(first) => {
            let OneBacking { allocation, raw } = first;
            let slot = into_slot<Node>(raw);
            let life0 = lifetime_domain();
            let p = loan_read(life0) { |stable| initialize(slot, Node { key: u8(17) }, stable) };
            let final = loop (s = Owner { original: p, capacity: allocation, life: life0, n: usize(0), m: u32(0) }) {
                let Owner { original, capacity, life, n, m } = s;
                if (n < usize(3)) { continue(Owner { original: original, capacity: capacity, life: life, n: n + usize(1), m: u32(2) }); }
                else { break Owner { original: original, capacity: capacity, life: life, n: n, m: m }; }
            };
            let Owner { original, capacity, life, n, m } = final;
            let vacant = loan_exclusive_read(life) { |ending| destroy(original, ending) };
            let raw2 = erase_slot<Node>(vacant);
            finalize_domain(life);
            deallocate(capacity, raw2)
        },
    }
}
