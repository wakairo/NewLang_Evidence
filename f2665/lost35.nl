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
export(c) fn go(c: bool, d: bool) -> u8 { match open(u8(1)) { Vacant => { u8(0) }, Sealed(a) => { let Claim { root: s1, room: s2, rule: s3 } = a; let lw = loan_read(s3) { |s| let q = ref_from_ptr(read, s1, s); ptr_from_ref(q) }; let a0 = Claim { root: lw, room: s2, rule: s3 }; let k = loop (o = a0, i = u8(0)) { if (i < u8(3)) { if (i == u8(0)) { match open(u8(1)) { Vacant => { break o; }, Sealed(m) => { let q9 = shut(o); continue(m, i + u8(1)); }, } } else { let Claim { root: r1, room: r2, rule: r3 } = o; loan_read(r3) { |s| let w = ref_from_ptr(write, r1, s); store(w@seal, u8(3)) }; continue(Claim { root: r1, room: r2, rule: r3 }, i + u8(1)); } } else { break o; } }; shut(k) }, } }
fn main() -> unit { unit }
