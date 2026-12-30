struct Gauge { a: u8, b: u8, }
struct Stamp { tag: u8, }
struct Tray { paper: ptr<Stamp>, term: LifetimeDomain, chamber: Allocation, }
struct Cradle { store: Allocation, point: ptr<Gauge>, leash: LifetimeDomain, }
struct Notice { mark: u8, extra: u8, }
sum Packet { Sample(Cradle), Quiet, Message(Notice), Sealed(Tray), }

fn pack_tray(tray: Tray) -> Packet {
    let handed = tray;
    return Packet::Sealed(handed);
}

fn pack_cradle(cradle: Cradle) -> Packet {
    Packet::Sample(cradle)
}

fn discharge(packet: Packet) -> u8 {
    match packet {
        Sealed(tray) => {
            let Tray { term, chamber, paper } = tray;
            let s = loan_read(term) { |scope| read(ref_from_ptr(read, paper, scope)) };
            let slot = loan_exclusive_read(term) { |stop| destroy(paper, stop) };
            finalize_domain(term);
            deallocate(chamber, erase_slot<Stamp>(slot));
            s@tag
        },
        Message(notice) => { assert(notice@extra == u8(114)); notice@mark },
        Quiet => { u8(3) },
        Sample(cradle) => {
            let Cradle { point, leash, store } = cradle;
            let s = loan_read(leash) { |scope| read(ref_from_ptr(read, point, scope)) };
            let slot = loan_exclusive_read(leash) { |stop| destroy(point, stop) };
            deallocate(store, erase_slot<Gauge>(slot));
            finalize_domain(leash);
            s@b
        },
    }
}

fn main() -> unit {
    let empty = discharge(Packet::Quiet);
    assert(empty == u8(3));
    let message = discharge(Packet::Message(Notice { mark: u8(97), extra: u8(114) }));
    assert(message == u8(97));
    match try_allocate_one<Stamp>() {
        None => { unit },
        Some(first) => {
            let OneBacking { allocation: held_a, raw: raw_a } = first;
            let slot_a = into_slot<Stamp>(raw_a);
            let term_a = lifetime_domain();
            let ptr_a = loan_read(term_a) { |scope| initialize(slot_a, Stamp { tag: u8(41) }, scope) };
            match try_allocate_one<Gauge>() {
                None => {
                    let packet_a = pack_tray(Tray { paper: ptr_a, term: term_a, chamber: held_a });
                    let s = discharge(packet_a);
                    assert(s == u8(41));
                },
                Some(second) => {
                    let OneBacking { allocation: held_b, raw: raw_b } = second;
                    let slot_b = into_slot<Gauge>(raw_b);
                    let term_b = lifetime_domain();
                    let ptr_b = loan_read(term_b) { |scope| initialize(slot_b, Gauge { a: u8(5), b: u8(83) }, scope) };
                    let packet_a = pack_tray(Tray { paper: ptr_a, term: term_a, chamber: held_a });
                    let packet_b = pack_cradle(Cradle { store: held_b, point: ptr_b, leash: term_b });
                    let b = discharge(packet_b);
                    let again = discharge(packet_b);
                    assert(b == u8(83));
                    let a = discharge(packet_a);
                    assert(a == u8(41));
                },
            }
        },
    }
}
