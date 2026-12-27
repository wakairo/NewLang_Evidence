struct T { x: u8, y: u8, z: u8 }
fn f(a: usize, b: usize) -> u8 { match try_allocate_one<T>() { None => { u8(0) }, Some(g) => { let OneBacking { allocation, raw } = g; loan_read(raw) { |s| if (a < usize(2) && b <= usize(1)) { if (a < usize(1)) { unit } else { if (a < b) { copy_raw_bytes(s, a, s, a, usize(3)); unit } else { unit } } } else { unit } }; deallocate(allocation, raw); u8(1) } } }
