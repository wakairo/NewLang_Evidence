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
export(c) fn go(c: bool, d: bool) -> u8 { match open(u8(1)) { Vacant => { u8(0) }, Sealed(a) => { match open(u8(1)) { Vacant => { let wa = shut(a); u8(0) }, Sealed(b) => { let Claim { root: rx1, room: mx2, rule: ux3 } = b; let Claim { root: rx4, room: mx5, rule: ux6 } = a; let ox7 = Claim { root: rx4, room: mx2, rule: ux3 }; let ox8 = Claim { root: rx1, room: mx5, rule: ux6 }; let ox28 = loop (lx9 = ox8, lx10 = Cabinet::Sealed(ox7), ix12 = u8(0)) { let ox13 = match lx10 { Vacant => { let hx14 = shut(lx9); let tx15 = Array<u8,4> { u8(1), u8(2), u8(3), u8(0) }; let gx16 = loan_read(tx15) { |q| read(element(array_span(q), usize(hx14))) }; return u8(0); }, Sealed(z) => { z }, }; if (ix12 >= u8(2)) { let hx17 = shut(lx9); let tx18 = Array<u8,4> { u8(1), u8(2), u8(3), u8(0) }; let gx19 = loan_read(tx18) { |q| read(element(array_span(q), usize(hx17))) }; break ox13; } else { unit }; let Claim { root: rx20, room: mx21, rule: ux22 } = lx9; let ox23 = Claim { root: rx20, room: mx21, rule: ux22 }; let Claim { root: rx24, room: mx25, rule: ux26 } = ox13; let ox27 = build(rx24, mx25, ux26); continue(ox23, Cabinet::Sealed(ox27), ix12 + u8(1)); }; let ox29 = relay(ox28); let Claim { root: rx30, room: mx31, rule: ux32 } = ox29; loan_read(ux32) { |s| let w = ref_from_ptr(write, rx30, s); store(w@seal, u8(2)) }; let ox33 = Claim { root: rx30, room: mx31, rule: ux32 }; let hx34 = shut(ox33); u8(1) }, } }, } }
fn main() -> unit { unit }
