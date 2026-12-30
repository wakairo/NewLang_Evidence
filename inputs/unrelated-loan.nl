struct Token { mark: u8, }
struct Carrier { link: ptr<Token>, bank: Allocation, life: LifetimeDomain, }
fn relay(cargo: Carrier) -> Carrier { let receiver = cargo; return receiver; }
fn end(cargo: Carrier) -> u8 {
    let Carrier { link, bank, life } = cargo;
    let v = loan_read(life) { |g| read(ref_from_ptr(read, link, g)) };
    let slot = loan_exclusive_read(life) { |g| destroy(link, g) };
    deallocate(bank, erase_slot<Token>(slot));
    finalize_domain(life);
    v@mark
}
fn main() -> unit {
    match try_allocate_one<Token>() {
        None => { unit },
        Some(g) => {
            let OneBacking { allocation, raw } = g;
            let slot = into_slot<Token>(raw);
            let life = lifetime_domain();
            let p = loan_read(life) { |g| initialize(slot, Token { mark: u8(73) }, g) };
            let donor = Carrier { link: p, bank: allocation, life: life };
let independent = u8(21);
    let value = loan_read(independent) { |r|
        let before = read(r);
        let receiver = relay(donor);
        let got = end(receiver);
        let after = read(r);
        assert(before == after);
        got
    };
    assert(value == u8(73));
        },
    }
}
