struct Node { next: Option<ptr<Node>>, previous: Option<ptr<Node>>, key: u8 }
struct Owner { original: ptr<Node>, capacity: Allocation, life: LifetimeDomain }
sum Holding { Empty, Held(Owner), }

fn deposit(sink: ref<write,Holding>, owner: Owner) -> Holding {
    replace(sink, Holding::Held(owner))
}

fn empty_or_end(value: Holding) -> u8 {
    match value {
        Empty => { u8(0) },
        Held(owner) => {
            let Owner { original, capacity, life } = owner;
            let key = loan_read(life) { |stable|
                let r = ref_from_ptr(read, original, stable);
                read(r@key)
            };
            let vacant = loan_exclusive_read(life) { |ending| destroy(original, ending) };
            let raw = erase_slot<Node>(vacant);
            finalize_domain(life);
            deallocate(capacity, raw);
            key
        },
    }
}

fn main() -> unit {
    let custody = Holding::Empty;
    let first = empty_or_end(custody);
    let second = empty_or_end(custody);
    assert(first == second);
}
