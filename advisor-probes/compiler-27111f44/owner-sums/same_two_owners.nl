struct Pair { first: LifetimeDomain, second: LifetimeDomain, count: usize }

fn main() -> unit {
    let initial = Pair { first: lifetime_domain(), second: lifetime_domain(), count: usize(0) };
    let done = loop (state = initial) {
        let Pair { first, second, count } = state;
        if (count < usize(2)) {
            continue(Pair { first: first, second: second, count: count + usize(1) });
        } else {
            break Pair { first: first, second: second, count: count };
        }
    };
    let Pair { first, second, count } = done;
    finalize_domain(first);
    finalize_domain(second);
    assert(count == usize(2));
}
