fn find(s: span<read,i32>, x: i32) -> usize {
    loop (lo = usize(0), hi = len(s)) {
        if (lo >= hi || hi > len(s)) { return usize(0); } else { unit };
        let mid = lo + { { hi - lo } / usize(2) };
        let v = read(element(s, mid));
        if (v < x) { continue(mid + usize(1), hi); } else { continue(lo, mid); }
    }
}
fn main() -> unit { unit }
