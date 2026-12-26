#include "ext.h"
extern void h_mark(void);
void x_move(uint8_t *d, size_t dn, const uint8_t *s, size_t sn) { h_mark(); for (size_t i = 0; i < dn && i < sn; i++) d[i] = s[i]; }
