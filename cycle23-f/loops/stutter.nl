fn count_up() -> usize { loop (i = usize(0)) {
    if (i < usize(3)) { continue(i + usize(1)); } else { break i; }
} }
    fn through() -> usize { count_up() }
    fn main() -> unit {
        let a = through();
        assert(a == usize(3));
    }
