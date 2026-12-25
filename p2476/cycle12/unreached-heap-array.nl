struct Node { next: Option<ptr<Node>>, key: u8 }
struct Owner0 { allocation0: Allocation, raw0: Storage }
fn own0(bundle: OneBacking) -> Owner0 { let OneBacking { allocation, raw } = bundle; Owner0 { allocation0: allocation, raw0: raw } }
struct Owner1 { allocation1: Allocation, raw1: Storage }
fn own1(bundle: OneBacking) -> Owner1 { let OneBacking { allocation, raw } = bundle; Owner1 { allocation1: allocation, raw1: raw } }
fn drop(o: Option<HeapArray<u8>>) -> unit { match o { None => { unit }, Some(x) => { release_heap(x); unit }, } }
fn main() -> unit {
let b0 = match try_allocate_one<Node>() { None => { return unit; }, Some(bundle) => { bundle }, };
let b1 = match try_allocate_one<Node>() { None => { { let OneBacking { allocation, raw } = b0; deallocate(allocation, raw); }; return unit; }, Some(bundle) => { bundle }, };
let Owner0 { allocation0, raw0 } = own0(b0); let s0 = into_slot<Node>(raw0);
let Owner1 { allocation1, raw1 } = own1(b1); let s1 = into_slot<Node>(raw1);
let life = lifetime_domain();
let p0 = loan_read(life) { |stable| initialize(s0, Node { next: Option<ptr<Node>>::None, key: u8(0) }, stable) };
let p1 = loan_read(life) { |stable| initialize(s1, Node { next: Option<ptr<Node>>::None, key: u8(1) }, stable) };
let e1 = loan_exclusive_read(life) { |ending| destroy(p1, ending) }; deallocate(allocation1, erase_slot<Node>(e1));
let e0 = loan_exclusive_read(life) { |ending| destroy(p0, ending) }; deallocate(allocation0, erase_slot<Node>(e0));
finalize_domain(life)
}
