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
fn mid_i8(v: i8) -> i8 {
    let r = x_i8(v);
    return r;
}
export(c) fn go_i8(v: i8) -> i8 {
    let r = mid_i8(v);
    r
}
fn mid_i16(v: i16) -> i16 {
    let r = x_i16(v);
    return r;
}
export(c) fn go_i16(v: i16) -> i16 {
    let r = mid_i16(v);
    r
}
fn mid_i32(v: i32) -> i32 {
    let r = x_i32(v);
    return r;
}
export(c) fn go_i32(v: i32) -> i32 {
    let r = mid_i32(v);
    r
}
fn mid_i64(v: i64) -> i64 {
    let r = x_i64(v);
    return r;
}
export(c) fn go_i64(v: i64) -> i64 {
    let r = mid_i64(v);
    r
}
fn mid_u8(v: u8) -> u8 {
    let r = x_u8(v);
    return r;
}
export(c) fn go_u8(v: u8) -> u8 {
    let r = mid_u8(v);
    r
}
fn mid_u16(v: u16) -> u16 {
    let r = x_u16(v);
    return r;
}
export(c) fn go_u16(v: u16) -> u16 {
    let r = mid_u16(v);
    r
}
fn mid_u32(v: u32) -> u32 {
    let r = x_u32(v);
    return r;
}
export(c) fn go_u32(v: u32) -> u32 {
    let r = mid_u32(v);
    r
}
fn mid_u64(v: u64) -> u64 {
    let r = x_u64(v);
    return r;
}
export(c) fn go_u64(v: u64) -> u64 {
    let r = mid_u64(v);
    r
}
fn mid_m8(v: m8) -> m8 {
    let r = x_m8(v);
    return r;
}
export(c) fn go_m8(v: m8) -> m8 {
    let r = mid_m8(v);
    r
}
fn mid_m16(v: m16) -> m16 {
    let r = x_m16(v);
    return r;
}
export(c) fn go_m16(v: m16) -> m16 {
    let r = mid_m16(v);
    r
}
fn mid_m32(v: m32) -> m32 {
    let r = x_m32(v);
    return r;
}
export(c) fn go_m32(v: m32) -> m32 {
    let r = mid_m32(v);
    r
}
fn mid_m64(v: m64) -> m64 {
    let r = x_m64(v);
    return r;
}
export(c) fn go_m64(v: m64) -> m64 {
    let r = mid_m64(v);
    r
}
fn mid_usize(v: usize) -> usize {
    let r = x_usize(v);
    return r;
}
export(c) fn go_usize(v: usize) -> usize {
    let r = mid_usize(v);
    r
}
fn mid_bool(v: bool) -> bool {
    let r = x_bool(v);
    return r;
}
export(c) fn go_bool(v: bool) -> bool {
    let r = mid_bool(v);
    r
}
fn mid_byte(v: byte) -> byte {
    let r = x_byte(v);
    return r;
}
export(c) fn go_byte(v: byte) -> byte {
    let r = mid_byte(v);
    r
}
export(c) fn go_note(v: i32) -> i32 {
    let u = x_note(v);
    let r = x_noted();
    return r;
}
