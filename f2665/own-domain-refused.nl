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
export(c) fn go(c: bool, d: bool) -> u8 { match open(u8(2)) { Vacant => { u8(0) }, Sealed(a) => { match open(u8(200)) { Vacant => { shut(a) }, Sealed(b) => { let k = if (c) { let Claim { root: p, room: q, rule: r } = b; let ex = loan_exclusive_read(r) { |e| destroy(p, e) }; let wx = erase_slot<Letter>(ex); finalize_domain(r); deallocate(q, wx); a } else { let Claim { root: p, room: q, rule: r } = a; let ey = loan_exclusive_read(r) { |e| destroy(p, e) }; let wy = erase_slot<Letter>(ey); finalize_domain(r); deallocate(q, wy); b }; let Claim { root: kr, room: ko, rule: kd } = k; let o = loan_read(kd) { |s| let r = ref_from_ptr(read, kr, s); read(r@seal) }; let e1 = loan_exclusive_read(kd) { |e| destroy(kr, e) }; let w1 = erase_slot<Letter>(e1); finalize_domain(kd); deallocate(ko, w1); o }, } }, } }
fn main() -> unit { unit }
