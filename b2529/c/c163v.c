#include <stdint.h>
#include <stdbool.h>
uint8_t byte_class_value(const bool *isprint, const bool *isspace, uint32_t wide_char, bool single_byte)
{ if (single_byte && wide_char <= 255) return 1 + (isprint[wide_char] ? 2 : 0) + (isspace[wide_char] ? 0 : 4); return 0; }
