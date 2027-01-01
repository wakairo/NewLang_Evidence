struct Letter { seal: u8 }
struct Claim { root: ptr<Letter>, room: Allocation, rule: LifetimeDomain }
sum Cabinet { Vacant, Sealed(Claim), }
fn shut(c: Claim) -> u8 {
    let Claim { root, room, rule } = c;
    let empty = loan_exclusive_read(rule) { |e| destroy(root, e) };
    let raw = erase_slot<Letter>(empty); finalize_domain(rule); deallocate(room, raw); u8(1)
}
fn open(v: u8) -> Cabinet {
    match try_allocate_one<Letter>() {
        None => { Cabinet::Vacant },
        Some(g) => {
            let OneBacking { allocation: m, raw: w } = g; let p = into_slot<Letter>(w); let r = lifetime_domain();
            let q = loan_read(r) { |s| initialize(p, Letter { seal: v }, s) };
            Cabinet::Sealed(Claim { root: q, room: m, rule: r })
        },
    }
}
export(c) fn go() -> u8 {
    match open(u8(2)) {
        Vacant => { u8(0) },
        Sealed(a) => { let k = Cabinet::Vacant; match k { Vacant => { shut(a) }, Sealed(z) => { shut(z) }, } },
    }
}
fn main() -> unit { unit }
