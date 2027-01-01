struct Letter { seal: u8 }
struct Claim { root: ptr<Letter>, room: Allocation, rule: LifetimeDomain }
sum Cabinet { Vacant, Sealed(Claim), }
fn shut(c: Claim) -> u8 {
    let Claim { root, room, rule } = c;
    let empty = loan_exclusive_read(rule) { |e| destroy(root, e) };
    let raw = erase_slot<Letter>(empty); finalize_domain(rule); deallocate(room, raw); u8(1)
}
fn f(a: Claim) -> Cabinet { let Claim { root, room, rule } = a; loan_read(rule) { |s| let w = ref_from_ptr(write, root, s); store(w@seal, u8(1)) }; let k = Cabinet::Sealed(Claim { root: root, room: room, rule: rule }); let r = loop (l = k, i = u8(0)) { if (i >= u8(2)) { break l; } else { unit }; continue(l, i + u8(1)); }; r }
fn main() -> unit { unit }
