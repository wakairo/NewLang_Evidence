export(c) fn past_root(nonnull primes: ref<read,Array<i16,675>>, i: usize, t0: u64) -> bool {
    if (i >= usize(668)) { return true; } else { unit };
    let next = i + usize(8);
    if (usize(668) <= next) { return true; } else { unit };
    let p = i32(read(element(array_span(primes), i + usize(8))));
    let q = p * p;
    if (q < i32(0)) { return false; } else { unit };
    u64(q) > t0
}
