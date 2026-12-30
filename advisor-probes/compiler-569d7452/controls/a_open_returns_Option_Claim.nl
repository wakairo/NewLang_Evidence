struct Letter { seal: u8 }
struct Claim { root: ptr<Letter>, room: Allocation, rule: LifetimeDomain }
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
fn open_letter(v: u8) -> Option<Claim> {
    match try_allocate_one<Letter>() {
        None => { Option<Claim>::None },
        Some(grant) => {
            let OneBacking { allocation: room, raw } = grant;
            let place = into_slot<Letter>(raw);
            let rule = lifetime_domain();
            let root = loan_read(rule) { |stable| initialize(place, Letter { seal: v }, stable) };
            Option<Claim>::Some(Claim { root: root, room: room, rule: rule })
        },
    }
}
fn main() -> unit { match open_letter(u8(5)) { None => { unit }, Some(c) => { let n = end_claim(c); assert(n == u8(5)) }, } }
