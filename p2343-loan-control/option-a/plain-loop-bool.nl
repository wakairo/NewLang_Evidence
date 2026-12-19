fn main() -> unit { let good = loop (i = usize(0)) { if (i < usize(2)) { continue(i + usize(1)); } else { break i == usize(2); } }; assert(good); unit }
