fn side(on: bool) -> usize { if (on) { loop (i = usize(0)) {
    if (i < usize(3)) { continue(i + usize(1)); } else { break i; }
} } else { usize(8) } }
    fn main() -> unit {
        let a = side(true);
        let b = side(false);
        assert(a == usize(3));
        assert(b == usize(8));
    }
