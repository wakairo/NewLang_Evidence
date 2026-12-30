struct Letter { seal: u8 }
struct Claim { root: ptr<Letter>, room: Allocation, rule: LifetimeDomain }
sum Cabinet { Vacant, Sealed(Claim), }
fn swap_in(slot: ref<write,Cabinet>, next: Cabinet) -> Cabinet { replace(slot, next) }
fn main() -> unit { let c = Cabinet::Vacant; let o = loan_write(c) { |w| swap_in(w, Cabinet::Vacant) };
 match o { Vacant => { unit }, Sealed(k) => { let Claim { root, room, rule } = k; unit }, } }
