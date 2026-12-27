struct T { x: u8, y: u8, z: u8 }
fn f(a: usize) -> u8 { match try_allocate_one<T>() { None => { u8(0) }, Some(g) => { let OneBacking { allocation, raw } = g;
 if (a < usize(3)) { loan_read(raw) { |s| storage_write_byte(s, a, byte(u8(1))); unit }; deallocate(allocation, raw); u8(1) } else { deallocate(allocation, raw); u8(0) } } } }
