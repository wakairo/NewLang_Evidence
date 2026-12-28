fn ok(a: span<read,usize>, i: usize) -> bool { let v = i < len(a); v }
export(c) fn go(nonnull a: span<write,usize>, nonnull b: span<read,usize>, k: usize) -> usize {
    let mid = len(a) / usize(2);
    loop (i = usize(0), sum = usize(0), more = true) {
        let inside = i < len(a);
        let both = inside && i < len(b);
        if (!more || !inside) { return sum; } else { unit };
        let v = read(element(a, i));
        let small = v < len(b);
        if (both && small) {
            let w = read(element(b, v));
            let next = i + usize(1);
            let fits = w < len(a);
            if (fits) { store(element(a, w), read(element(b, i))); } else { unit };
            continue(next, if (sum < usize(1000)) { sum + usize(1) } else { sum }, next < len(b));
        } else {
            let far = i + usize(2);
            let t = far <= len(a);
            if (t) { store(element(a, far - usize(1)), mid); continue(far, sum, t); } else { return i; }
        }
    }
}
