struct Letter { seal: u8 }
struct Claim { root: ptr<Letter>, room: Allocation, rule: LifetimeDomain }
sum Cabinet { Vacant, Sealed(Claim), }
fn end_claim(claim: Claim) -> u8 {
    let Claim { root, room, rule } = claim;
            let letter = loan_read(rule) { |stable|
                let actual = ref_from_ptr(read, root, stable);
                read(actual)
            };
            let open = loan_exclusive_read(rule) { |ending| destroy(root, ending) };
            let all = erase_slot<Letter>(open);
            finalize_domain(rule);
            deallocate(room, all);
            letter@seal
}
fn fill(grant: OneBacking, v: u8) -> Cabinet {
            let OneBacking { allocation: room, raw } = grant;
            let place = into_slot<Letter>(raw);
            let rule = lifetime_domain();
            let root = loan_read(rule) { |stable| initialize(place, Letter { seal: v }, stable) };
            Cabinet::Sealed(Claim { root: root, room: room, rule: rule })
}
fn close_letter(c: Cabinet) -> u8 { match c { Vacant => { u8(0) }, Sealed(claim) => { end_claim(claim) }, } }
fn main() -> unit { match try_allocate_one<Letter>() { None => { unit }, Some(grant) => { let c = fill(grant, u8(5)); let n = close_letter(c); assert(n == u8(5)) }, } }
