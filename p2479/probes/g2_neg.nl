struct Node { next: Option<ptr<Node>>, prev: Option<ptr<Node>>, key: u32 }
fn main() -> unit {
    let ga = match try_allocate_one<Node>() {
        None => { return unit; },
        Some(p) => { p },
    };
    let gb = match try_allocate_one<Node>() {
        None => {
            
            
            return unit;
        },
        Some(p) => { p },
    };
    let OneBacking { allocation, raw } = ga; let aa = allocation; let ra = raw;
    let OneBacking { allocation, raw } = gb; let ab = allocation; let rb = raw;
    let life = lifetime_domain();
    let sa = into_slot<Node>(ra);
    let sb = into_slot<Node>(rb);
    let a = loan_read(life) { |s| initialize(sa, Node { next: Option<ptr<Node>>::None, prev: Option<ptr<Node>>::None, key: u32(7) }, s) };
    let b = loan_read(life) { |s| initialize(sb, Node { next: Option<ptr<Node>>::Some(a), prev: Option<ptr<Node>>::None, key: u32(9) }, s) };
    let k = loan_read(life) { |s| let r = ref_from_ptr(read, a, s); read(r@key) };
    assert(k == u32(7));
    let eb = loan_exclusive_read(life) { |e| destroy(b, e) };
    deallocate(ab, erase_slot<Node>(eb));
    let ea = loan_exclusive_read(life) { |e| destroy(a, e) };
    deallocate(aa, erase_slot<Node>(ea));
    finalize_domain(life)
}
