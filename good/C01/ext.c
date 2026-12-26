#include "ext.h"
static int32_t noted;
int8_t x_i8(int8_t v) { return (int8_t)(v - 1); }
int16_t x_i16(int16_t v) { return (int16_t)(v / 2); }
int32_t x_i32(int32_t v) { return -v; }
int64_t x_i64(int64_t v) { return v + 1; }
uint8_t x_u8(uint8_t v) { return (uint8_t)(255 - v); }
uint16_t x_u16(uint16_t v) { return (uint16_t)(v / 3); }
uint32_t x_u32(uint32_t v) { return ~v; }
uint64_t x_u64(uint64_t v) { return v >> 1; }
uint8_t x_m8(uint8_t v) { return (uint8_t)(v + 1); }
uint16_t x_m16(uint16_t v) { return (uint16_t)(v + 1); }
uint32_t x_m32(uint32_t v) { return v + 1u; }
uint64_t x_m64(uint64_t v) { return v + 1u; }
size_t x_usize(size_t v) { return v + 3u; }
bool x_bool(bool v) { return !v; }
uint8_t x_byte(uint8_t v) { return (uint8_t)(v ^ 0xF0); }
void x_note(int32_t v) { noted = v; }
int32_t x_noted(void) { return noted; }
