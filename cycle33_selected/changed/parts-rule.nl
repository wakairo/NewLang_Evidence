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
fn step(root: ptr<Letter>, room: Allocation, rule: LifetimeDomain, c: bool) -> Cabinet { if (c) { let e = loan_exclusive_read(rule) { |x1| destroy(root, x1) }; let r2 = erase_slot<Letter>(e); let p2 = into_slot<Letter>(r2); let n2 = loan_read(rule) { |s| initialize(p2, Letter { seal: u8(1) }, s) }; Cabinet::Sealed(Claim { root: n2, room: room, rule: rule }) } else { let q = shut(Claim { root: root, room: room, rule: rule }); Cabinet::Vacant } }
fn go(c: bool) -> u8 { match open(u8(2)) { Vacant => { u8(0) }, Sealed(a) => { match open(u8(3)) { Vacant => { shut(a) }, Sealed(b) => { let Claim { root: ar, room: ao, rule: ad } = a; let Claim { root: br, room: bo, rule: bd } = b; let x = close(step(ar, ao, bd, c)); close(step(br, bo, ad, c)) }, } }, } }
fn main() -> unit { let a = go(true); let b = go(false); unit }
