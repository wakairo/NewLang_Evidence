// ASSERT-CONDITION-PROFILE
fn z(s: span<read,u8>, i: usize) -> u8 { assert(i < len(s)); read(element(s, i)) }
