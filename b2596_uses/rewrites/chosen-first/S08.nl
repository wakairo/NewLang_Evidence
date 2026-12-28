fn cross_out(composite: span<write,bool>, prime: usize) -> unit {
    if (prime == usize(0)) { return unit; } else { };
    loop (n = prime) {
        if (n >= len(composite)) { break unit; } else { };
        if (n % prime == usize(0) && n / prime >= prime) { store(element(composite, n), true) } else { };
        continue(n + usize(1));
    }
}
fn report(composite: span<read,bool>) -> PrimeReport {
    let size = len(composite);
    loop (above = size, count = usize(0), last = usize(0), next = usize(0), twins = usize(0)) {
        if (above <= usize(2)) { break PrimeReport { count: count, last: last, twins: twins }; } else { };
        let n = above - usize(1);
        assert(n < size);
        if (read(element(composite, n))) { continue(n, count, last, next, twins); } else { };
        assert(count <= size - above && twins <= size - above);
        let pair = next > n && next - n == usize(2);
        continue(n, count + usize(1), if (count == usize(0)) { n } else { last }, n, if (pair) { twins + usize(1) } else { twins });
    }
}
