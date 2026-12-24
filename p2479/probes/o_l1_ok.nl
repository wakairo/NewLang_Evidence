struct Lease { location: ptr<Node>, allotment: Allocation, region: LifetimeDomain }
struct Node { v: u16, next: Option<ptr<Node>> }
fn relay(l: Lease) -> Lease { l }
fn relay2(l: Lease) -> Lease { let m = relay(l); relay(m) }
fn close(l: Lease) -> unit {
    let Lease { location, allotment, region } = l;
    let empty = loan_exclusive_read(region) { |ending| destroy(location, ending) };
    finalize_domain(region);
    let whole = erase_slot<Node>(empty);
    deallocate(allotment, whole)
}
fn main() -> unit {
    match try_allocate_one<Node>() {
        None => { unit },
        Some(seed) => {
            let OneBacking { allocation, raw } = seed;
            let slot = into_slot<Node>(raw);
            let region = lifetime_domain();
            let position = loan_read(region) { |stable|
                initialize(slot, Node { v: u16(42), next: Option<ptr<Node>>::None }, stable)
            };
            let lease = Lease { region: region, location: position, allotment: allocation };
            close(relay2(lease))
        },
    }
}
