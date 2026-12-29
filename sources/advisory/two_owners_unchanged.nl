struct Pair { first: LifetimeDomain, second: LifetimeDomain, count: usize }

fn main() -> unit {
    let initial = Pair { first: lifetime_domain(), second: lifetime_domain(), count: usize(0) };
    let done = loop (state = initial, iteration = usize(0)) {
        if (iteration < usize(2)) {
            continue(state, iteration + usize(1));
        } else {
            break state;
        }
    };
    let Pair { first, second, count } = done;
    finalize_domain(first);
    finalize_domain(second);
    assert(count == usize(0));
}
