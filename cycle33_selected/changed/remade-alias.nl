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
fn go(c: bool, d: bool) -> u8 { match open(u8(2)) { Vacant => { u8(0) }, Sealed(z0) => { let Claim { root: a0, room: a1, rule: a2 } = z0; let old = a0; let k = Cabinet::Sealed(Claim { root: a0, room: a1, rule: a2 }); let j = match k { Vacant => { Cabinet::Vacant }, Sealed(z) => { let Claim { root, room, rule } = z; let e = loan_exclusive_read(rule) { |x1| destroy(root, x1) }; let n2 = loan_read(rule) { |s| initialize(e, Letter { seal: u8(1) }, s) }; Cabinet::Sealed(Claim { root: n2, room: room, rule: rule }) }, }; match j { Vacant => { u8(0) }, Sealed(y) => { let Claim { root: nr, room: no, rule: nd } = y; let v = loan_read(nd) { |s| let r = ref_from_ptr(read, old, s); read(r@seal) }; shut(Claim { root: nr, room: no, rule: nd }) }, } }, } }
fn main() -> unit { let a = go(true, true); let b = go(false, true); unit }
