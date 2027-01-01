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
fn pick(c: bool, d: bool) -> bool { if (c) { d } else { c } }
fn build(r: ptr<Letter>, m: Allocation, l: LifetimeDomain) -> Claim { Claim { root: r, room: m, rule: l } }
fn cut1(c: bool, d: bool) -> u8 { match try_allocate_one<Letter>() { None => { u8(1) }, Some(g8) => { let OneBacking { allocation: mg8, raw: wg8 } = g8; let pg8 = into_slot<Letter>(wg8); let rg8 = lifetime_domain(); let qg8 = loan_read(rg8) { |s| initialize(pg8, Letter { seal: u8(200) }, s) }; let z7 = Claim { root: qg8, room: mg8, rule: rg8 }; let o9 = shut(z7); u8(1) }, } }
export(c) fn go(c: bool, d: bool) -> u8 { match open(u8(2)) { Vacant => { u8(0) }, Sealed(a) => { let k1 = { let Claim { root: ro2, room: rm3, rule: ru4 } = a; let z5 = Claim { root: ro2, room: rm3, rule: ru4 }; Cabinet::Sealed(z5) }; match k1 { Vacant => { cut1(c, d) }, Sealed(z6) => { let k10 = { Cabinet::Sealed(z6) }; let o15 = close(k10); o15 }, } }, } }
fn main() -> unit { unit }
