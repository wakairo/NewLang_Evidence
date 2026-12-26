#include "mem_literal.h"
#ifndef SHEET_H
#define SHEET_H
uint8_t scan_primitive(const uint8_t *js, size_t js_len, uint32_t *pos);
static inline uint8_t scan_primitive_at(size_t js, size_t len, size_t pos)
{
	return scan_primitive((const uint8_t *)js, len, (uint32_t *)pos);
}
#endif
