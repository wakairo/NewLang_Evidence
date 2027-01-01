struct Letter { seal: u8 }
struct Claim { root: ptr<Letter>, room: Allocation, rule: LifetimeDomain }
sum Cabinet { Vacant, Sealed(Claim), }
fn shut(c: Claim) -> u8 {
    let Claim { root, room, rule } = c;
    let old = loan_read(rule) { |s| let r = ref_from_ptr(read, root, s); read(r@seal) };
    let empty = loan_exclusive_read(rule) { |e| destroy(root, e) };
    let raw = erase_slot<Letter>(empty); finalize_domain(rule); deallocate(room, raw); old
}
fn open(v: u8) -> Cabinet {
    match try_allocate_one<Letter>() {
        None => { Cabinet::Vacant },
        Some(grant) => {
            let OneBacking { allocation: room, raw } = grant; let place = into_slot<Letter>(raw); let rule = lifetime_domain();
            let root = loan_read(rule) { |s| initialize(place, Letter { seal: v }, s) };
            Cabinet::Sealed(Claim { root: root, room: room, rule: rule })
        },
    }
}
fn close(c: Cabinet) -> u8 { match c { Vacant => { u8(0) }, Sealed(k) => { shut(k) }, } }
fn other(x: u8) -> u8 { x }
fn relay(c: Claim) -> Claim { c }
fn table(i: u8) -> u8 { if (i < u8(8)) { i } else { u8(0) } }
fn fin(c: Cabinet) -> u8 { match c { Vacant => { u8(0) }, Sealed(a) => { let Claim { root, room, rule } = a; let e = loan_exclusive_read(rule) { |x1| destroy(root, x1) }; let n1 = loan_read(rule) { |s| initialize(e, Letter { seal: u8(1) }, s) }; let e2 = loan_exclusive_read(rule) { |x1| destroy(n1, x1) }; let n2 = loan_read(rule) { |s| initialize(e2, Letter { seal: u8(1) }, s) }; let q1 = shut(Claim { root: n2, room: room, rule: rule }); q1 }, } }
fn via(c: Cabinet, t: bool) -> Cabinet { match c { Vacant => { Cabinet::Vacant }, Sealed(a) => { if (t) { Cabinet::Sealed(a) } else { let Claim { root, room, rule } = a; let e = loan_exclusive_read(rule) { |x1| destroy(root, x1) }; let n1 = loan_read(rule) { |s| initialize(e, Letter { seal: u8(1) }, s) }; let e2 = loan_exclusive_read(rule) { |x1| destroy(n1, x1) }; let n2 = loan_read(rule) { |s| initialize(e2, Letter { seal: u8(1) }, s) }; let q1 = shut(Claim { root: n2, room: room, rule: rule }); Cabinet::Vacant } }, } }
export(c) fn go(c: bool, d: bool) -> u8 { let z = fin(open(u8(1))); close(via(open(u8(4)), c)) }
fn main() -> unit { unit }
