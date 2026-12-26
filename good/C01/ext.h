#ifndef EXT_H
#define EXT_H
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
int8_t x_i8(int8_t v);
int16_t x_i16(int16_t v);
int32_t x_i32(int32_t v);
int64_t x_i64(int64_t v);
uint8_t x_u8(uint8_t v);
uint16_t x_u16(uint16_t v);
uint32_t x_u32(uint32_t v);
uint64_t x_u64(uint64_t v);
uint8_t x_m8(uint8_t v);
uint16_t x_m16(uint16_t v);
uint32_t x_m32(uint32_t v);
uint64_t x_m64(uint64_t v);
size_t x_usize(size_t v);
bool x_bool(bool v);
uint8_t x_byte(uint8_t v);
void x_note(int32_t v);
int32_t x_noted(void);
#endif
