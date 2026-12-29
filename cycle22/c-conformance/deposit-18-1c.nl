struct Owner { life: LifetimeDomain, mark: u8 }
sum Holding { Empty, Held(Owner), }

fn deposit(sink: ref<write,Holding>, owner: Owner) -> Holding {
    replace(sink, Holding::Held(owner))
}

fn mark_and_end(old: Holding) -> u8 {
    match old {
        Empty => { u8(0) },
        Held(owner) => {
            let Owner { life, mark } = owner;
            finalize_domain(life);
            mark
        },
    }
}

fn main() -> unit {
    let sink = Holding::Empty;
    let first = Owner { life: lifetime_domain(), mark: u8(1) };
    let previous = loan_write(sink) { |w| deposit(w, first) };
    let a = mark_and_end(previous);
    assert(a == u8(0));
    let second = Owner { life: lifetime_domain(), mark: u8(2) };
    let previous_second = loan_write(sink) { |w| deposit(w, second) };
    let b = mark_and_end(previous_second);
    assert(b == u8(1));
    let c = mark_and_end(sink);
    assert(c == u8(2));
}
