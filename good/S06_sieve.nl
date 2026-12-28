struct Primes { count: usize, last: usize }

fn cross_out(marks: span<write,bool>, p: usize) -> unit {
    if (p == usize(0)) { return unit; } else { };
    loop (i = p) {
        if (i < len(marks) && p < len(marks) - i) {
            store(element(marks, i + p), true);
            continue(i + p);
        } else { break unit; }
    }
}

fn sieve(marks: span<write,bool>) -> Primes {
    loop (n = usize(2), count = usize(0), last = usize(0)) {
        if (n < len(marks)) {
            if (read(element(marks, n))) {
                continue(n + usize(1), count, last);
            } else {
                cross_out(marks, n);
                assert(count < n);
                continue(n + usize(1), count + usize(1), n);
            }
        } else { break Primes { count: count, last: last }; }
    }
}

fn primes_up_to(n: usize) -> Option<Primes> {
    if (n > usize(10000000)) { return Option<Primes>::None; } else { };
    match try_heap_array<bool>(n + usize(1)) {
        None => { Option<Primes>::None },
        Some(marks) => {
            let found = loan_write(marks) { |w| sieve(array_span(w)) };
            release_heap(marks);
            Option<Primes>::Some(found)
        },
    }
}

fn matches(found: Option<Primes>, count: usize, last: usize) -> bool {
    match found {
        None => { false },
        Some(p) => { p@count == count && p@last == last },
    }
}

fn main() -> unit {
    let small = matches(primes_up_to(usize(30)), usize(10), usize(29));
    assert(small);
    let thousand = matches(primes_up_to(usize(1000)), usize(168), usize(997));
    assert(thousand);
    let nothing = matches(primes_up_to(usize(1)), usize(0), usize(0));
    assert(nothing);
}
