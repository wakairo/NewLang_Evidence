struct Page { no: u8 }
struct Keep { at: ptr<Page>, mem: Allocation, life: LifetimeDomain }
sum Slot { Empty, Full(Keep), }
fn open(v: u8) -> Slot {
    match try_allocate_one<Page>() {
        None => { Slot::Empty },
        Some(grant) => {
            let OneBacking { allocation: mem, raw } = grant;
            let place = into_slot<Page>(raw);
            let life = lifetime_domain();
            let at = loan_read(life) { |stable| initialize(place, Page { no: v }, stable) };
            Slot::Full(Keep { at: at, mem: mem, life: life })
        },
    }
}
fn end(k: Keep) -> u8 {
    let Keep { at, mem, life } = k;
    let page = loan_read(life) { |stable| let here = ref_from_ptr(read, at, stable); read(here) };
    let gone = loan_exclusive_read(life) { |ending| destroy(at, ending) };
    let all = erase_slot<Page>(gone);
    finalize_domain(life);
    deallocate(mem, all);
    page@no
}
fn close(s: Slot) -> u8 { match s { Empty => { u8(0) }, Full(k) => { end(k) }, } }
fn probe(n: usize) -> bool { n % usize(2) == usize(0) }
fn twice(x: usize) -> usize { { x % usize(50) } * usize(2) }
fn pass(s: Slot) -> Slot { s }
sum Side { Left, Right, }
fn same(s: Slot, q: bool) -> Slot { if (q) { s } else { s } }
export(c) fn go(c: bool) -> u8 { close(same(open(u8(5)), c)) }
