fn never_called() -> usize { loop (i = usize(0)) {
    if (i < usize(3)) { continue(i + usize(1)); } else { break i; }
} }
    fn leaf(n: usize) -> usize { if (n < usize(7)) { n } else { usize(7) } }
    fn main() -> unit {
        let a = leaf(usize(12));
        assert(a == usize(7));
    }
