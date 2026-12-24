struct Node { next: Option<ptr<Node>>, prev: Option<ptr<Node>>, payload: u8 }
struct Evicted { life: LifetimeDomain, seen: u8 }
fn release(e: ptr<Node>, owner: Allocation, life: LifetimeDomain) -> Evicted {
    let vacant = loan_exclusive_read(life) { |ending| destroy(e, ending) };
    deallocate(owner, erase_slot<Node>(vacant));
    Evicted { life: life, seen: u8(1) }
}
fn main() -> unit {
    match try_allocate_one<Node>() {
        None => { unit },
        Some(grant) => {
            let life = lifetime_domain();
            let OneBacking { allocation, raw } = grant;
            let empty = into_slot<Node>(raw);
            let p = loan_read(life) { |s| initialize(empty, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(1) }, s) };
            let Evicted { life, seen } = release(p, allocation, life);
            assert(seen == u8(1));
            finalize_domain(life);
            unit
        },
    }
}
