unchecked extern(c) fn x_i8(v: i8) -> i8;
unchecked extern(c) fn x_i16(v: i16) -> i16;
unchecked extern(c) fn x_i32(v: i32) -> i32;
unchecked extern(c) fn x_i64(v: i64) -> i64;
unchecked extern(c) fn x_u8(v: u8) -> u8;
unchecked extern(c) fn x_u16(v: u16) -> u16;
unchecked extern(c) fn x_u32(v: u32) -> u32;
unchecked extern(c) fn x_u64(v: u64) -> u64;
unchecked extern(c) fn x_m8(v: m8) -> m8;
unchecked extern(c) fn x_m16(v: m16) -> m16;
unchecked extern(c) fn x_m32(v: m32) -> m32;
unchecked extern(c) fn x_m64(v: m64) -> m64;
unchecked extern(c) fn x_usize(v: usize) -> usize;
unchecked extern(c) fn x_bool(v: bool) -> bool;
unchecked extern(c) fn x_byte(v: byte) -> byte;
unchecked extern(c) fn x_note(v: i32) -> unit;
unchecked extern(c) fn x_noted() -> i32;
export(c) fn go_i8(v: i8) -> i8 { x_i8(v) }
export(c) fn go_i16(v: i16) -> i16 { x_i16(v) }
export(c) fn go_i32(v: i32) -> i32 { x_i32(v) }
export(c) fn go_i64(v: i64) -> i64 { x_i64(v) }
export(c) fn go_u8(v: u8) -> u8 { x_u8(v) }
export(c) fn go_u16(v: u16) -> u16 { x_u16(v) }
export(c) fn go_u32(v: u32) -> u32 { x_u32(v) }
export(c) fn go_u64(v: u64) -> u64 { x_u64(v) }
export(c) fn go_m8(v: m8) -> m8 { x_m8(v) }
export(c) fn go_m16(v: m16) -> m16 { x_m16(v) }
export(c) fn go_m32(v: m32) -> m32 { x_m32(v) }
export(c) fn go_m64(v: m64) -> m64 { x_m64(v) }
export(c) fn go_usize(v: usize) -> usize { x_usize(v) }
export(c) fn go_bool(v: bool) -> bool { x_bool(v) }
export(c) fn go_byte(v: byte) -> byte { x_byte(v) }
export(c) fn go_note(v: i32) -> i32 {
    x_note(v);
    x_noted()
}
