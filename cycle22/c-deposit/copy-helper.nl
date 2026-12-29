struct Key { mark: u8 }
sum Holding { Empty, Held(Key), }

fn deposit(sink: ref<write,Holding>, owner: Key) -> Holding {
    replace(sink, Holding::Held(owner))
}

fn stored_mark(value: Holding) -> u8 {
    match value {
        Empty => { u8(0) },
        Held(key) => { let Key { mark } = key; mark },
    }
}

fn main() -> unit {
    let sink = Holding::Empty;
    let initial = loan_write(sink) { |w| deposit(w, Key { mark: u8(1) }) };
    let prior = loan_write(sink) { |w| deposit(w, Key { mark: u8(2) }) };
    let first = stored_mark(initial);
    let second = stored_mark(prior);
    let last = stored_mark(sink);
    assert(first == u8(0));
    assert(second == u8(1));
    assert(last == u8(2));
}
