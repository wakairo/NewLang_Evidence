struct Node { next: Option<ptr<Node>>, previous: Option<ptr<Node>>, key: u8 }
struct Custodian { pointer: ptr<Node>, backing: Allocation, domain: LifetimeDomain }
sum Vault { Vacant, Stored(Custodian), }

fn store_owner(destination: ref<write,Vault>, owner: Custodian) -> Vault {
    replace(destination, Vault::Stored(owner))
}

fn end_owner(owner: Custodian) -> u8 {
    let Custodian { pointer, backing, domain } = owner;
    let key = loan_read(domain) { |stable|
        let r = ref_from_ptr(read, pointer, stable);
        read(r@key)
    };
    let vacant = loan_exclusive_read(domain) { |ending| destroy(pointer, ending) };
    let raw = erase_slot<Node>(vacant);
    finalize_domain(domain);
    deallocate(backing, raw);
    key
}

fn main() -> unit {
    match try_allocate_one<Node>() {
        None => {
            unit
        },
        Some(first) => {
            let OneBacking { allocation, raw } = first;
            let slot = into_slot<Node>(raw);
            let domain = lifetime_domain();
            let p = loan_read(domain) { |stable|
                initialize(slot, Node { next: Option<ptr<Node>>::None, previous: Option<ptr<Node>>::None, key: u8(17) }, stable)
            };
            let first_owner = Custodian { pointer: p, backing: allocation, domain: domain };
            let custody = Vault::Stored(first_owner);
            match try_allocate_one<Node>() {
                None => {
                    let first_key = match custody { Vacant => { u8(0) }, Stored(owner) => { end_owner(owner) }, };
                    assert(first_key == u8(17));
                },
                Some(second) => {
                    let OneBacking { allocation: second_allocation, raw: second_raw } = second;
                    let second_slot = into_slot<Node>(second_raw);
                    let second_life = lifetime_domain();
                    let q = loan_read(second_life) { |stable|
                        initialize(second_slot, Node { next: Option<ptr<Node>>::None, previous: Option<ptr<Node>>::None, key: u8(23) }, stable)
                    };
                    let second_owner = Custodian { pointer: q, backing: second_allocation, domain: second_life };
                    let displaced = loan_write(custody) { |destination| store_owner(destination, second_owner) };
                    let first_key = match displaced { Vacant => { u8(0) }, Stored(owner) => { end_owner(owner) }, };
                    let second_key = match custody { Vacant => { u8(0) }, Stored(owner) => { end_owner(owner) }, };
                    assert(first_key == u8(17) && second_key == u8(23));
                },
            }
        },
    }
}
