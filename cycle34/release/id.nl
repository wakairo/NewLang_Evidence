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
fn relay(c: Cabinet) -> Cabinet { c }
struct Count { n: u8, m: u8 }
fn close(c: Cabinet) -> u8 { match c { Vacant => { u8(0) }, Sealed(k) => { shut(k) }, } }

fn user(p: u8) -> u8 { let e = relay(Cabinet::Vacant); match e { Vacant => { u8(1) }, Sealed(k) => { let x = shut(k); u8(2) }, } }
fn user2(p: u8) -> u8 { let e = relay(if (p == u8(1)) { Cabinet::Vacant } else { open(p) }); match e { Vacant => { u8(1) }, Sealed(k) => { let x = shut(k); u8(2) }, } }

fn main() -> unit { let x = user(u8(0)); let y = user2(u8(1)); let z = user2(u8(3)); assert(x == u8(1)); assert(y == u8(1)); unit }
