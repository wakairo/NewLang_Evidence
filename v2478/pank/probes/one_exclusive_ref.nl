struct Node { next: Option<ptr<Node>>, prev: Option<ptr<Node>>, payload: u8 }
fn release(e: ptr<Node>, owner: Allocation, ending: exclusive ref<read,LifetimeDomain>) -> unit {
    let vacant = destroy(e, ending);
    let full = erase_slot<Node>(vacant);
    deallocate(owner, full)
}
fn main() -> unit {
    match try_allocate_one<Node>() {
        None => { unit },
        Some(grant) => {
            let life = lifetime_domain();
            let OneBacking { allocation, raw } = grant;
            let empty = into_slot<Node>(raw);
            let p = loan_read(life) { |s| initialize(empty, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, payload: u8(1) }, s) };
            loan_exclusive_read(life) { |ending| release(p, allocation, ending) };
            finalize_domain(life);
            unit
        },
    }
}
