#include "harness.h"
#include "unit.h"
#include "ext.h"
int main(void) {
T(go_i8(-127),-128); T(go_i16(-9),-4); T(go_i32(-7),7); T(go_i64(INT64_C(-5000000000)),INT64_C(-4999999999));
T(go_u8(5),250); T(go_u16(65535),21845); T(go_u32(0),4294967295u); T(go_u64(UINT64_MAX),INT64_MAX);
T(go_m8(255),0); T(go_m16(65535),0); T(go_m32(4294967295u),0); T(go_m64(UINT64_MAX),0);
T(go_usize(4),7); T(go_bool(true),false); T(go_bool(false),true); T(go_byte(0x0F),255);
T(go_note(-12),-12);
return h_done(); }
