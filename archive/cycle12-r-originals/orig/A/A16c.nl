export(c) fn find_even(x: u32) -> Option<u32> { let odd = x % u32(2); if (odd == u32(0)) { Option<u32>::Some(x) } else { Option<u32>::None } }
