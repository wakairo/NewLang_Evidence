struct Node { next: Option<ptr<Node>>, prev: Option<ptr<Node>>, payload: u8 }
fn release(e: ptr<Node>, owner: Allocation, life: LifetimeDomain) -> LifetimeDomain {
    let vacant = loan_exclusive_read(life) { |ending| destroy(e, ending) };
    deallocate(owner, erase_slot<Node>(vacant));
    life
}
fn middle(e: ptr<Node>, owner: Allocation, life: LifetimeDomain) -> LifetimeDomain {
    release(e, owner, life)
}
fn main() -> unit {
    match try_allocate_one<Node>() {
        None => { unit },
        Some(grant) => {
            let life = lifetime_domain();
            let OneBacking { allocation, raw } = grant;
            let empty = into_slot<Node>(raw);
            let p = loan_read(life) { |s| initialize(empty, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(1) }, s) };
            let left = middle(p, allocation, life);
            finalize_domain(left);
            unit
        },
    }
}
