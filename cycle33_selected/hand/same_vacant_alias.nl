struct Letter { seal: u8, mark: u8 }
struct Claim { root: ptr<Letter>, room: Allocation, rule: LifetimeDomain, tag: u8 }
sum Cabinet { Vacant, Sealed(Claim), }
fn shut(c: Claim) -> u8 {
    let Claim { root, room, rule, tag } = c;
    let old = loan_read(rule) { |s| let r = ref_from_ptr(read, root, s); read(r@seal) };
    let empty = loan_exclusive_read(rule) { |e| destroy(root, e) };
    let raw = erase_slot<Letter>(empty); finalize_domain(rule); deallocate(room, raw); old
}
fn open(v: u8) -> Cabinet {
    match try_allocate_one<Letter>() {
        None => { Cabinet::Vacant },
        Some(grant) => {
            let OneBacking { allocation: room, raw } = grant; let place = into_slot<Letter>(raw); let rule = lifetime_domain();
            let root = loan_read(rule) { |s| initialize(place, Letter { seal: v, mark: v }, s) };
            Cabinet::Sealed(Claim { root: root, room: room, rule: rule, tag: v })
        },
    }
}
fn close(c: Cabinet) -> u8 { match c { Vacant => { u8(0) }, Sealed(k) => { shut(k) }, } }
fn relay(c: Cabinet) -> Cabinet { c }
fn f(p: u8) -> u8 { match open(u8(2)) { Vacant => { u8(0) }, Sealed(a0) => { let Claim { root: ar, room: ao, rule: ad, tag: at } = a0; let a = Claim { root: ar, room: ao, rule: ad, tag: at }; let k = if (p == u8(1)) { Cabinet::Sealed(a) } else { let z = shut(a); Cabinet::Vacant }; match k { Vacant => { u8(0) }, Sealed(w) => { let Claim { root: kr, room: ko, rule: kd, tag: kt } = w; let o = loan_read(kd) { |s| let r = ref_from_ptr(read, ar, s); read(r@seal) }; shut(Claim { root: kr, room: ko, rule: kd, tag: kt }) }, } }, } }
fn main() -> unit { let x = f(u8(1)); let y = f(u8(2)); unit }
