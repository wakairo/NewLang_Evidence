fn sink(s: span<write,i32>, from: usize) -> unit {
    loop (j = from) {
        if (j == usize(0) || j >= len(s)) { break unit; } else { unit };
        let left = read(element(s, j - usize(1)));
        let here = read(element(s, j));
        if (left <= here) { break unit; } else { unit };
        store(element(s, j - usize(1)), here);
        store(element(s, j), left);
        continue(j - usize(1));
    }
}
fn sort(s: span<write,i32>) -> unit {
    loop (i = usize(1)) {
        if (i >= len(s)) { break unit; } else { unit };
        sink(s, i);
        continue(i + usize(1));
    }
}
fn find(s: span<read,i32>, x: i32) -> Option<usize> {
    loop (lo = usize(0), hi = len(s)) {
        if (lo >= hi || hi > len(s)) { return Option<usize>::None; } else { unit };
        let mid = lo + { { hi - lo } / usize(2) };
        let v = read(element(s, mid));
        if (v == x) { return Option<usize>::Some(mid); } else { unit };
        if (v < x) { continue(mid + usize(1), hi); } else { continue(lo, mid); }
    }
}
fn main() -> unit {
    let a = Array<i32,5>{i32(5), i32(-3), i32(9), i32(0), i32(4)};
    loan_write(a) { |w| sort(array_span(w)) };
    let at = loan_read(a) { |r| find(array_span(r), i32(5)) };
    match at { None => { assert(false); }, Some(i) => { assert(i == usize(3)); } }
}
