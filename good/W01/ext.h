#ifndef EXT_H
#define EXT_H
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
struct cfg_table { char key[8]; char val[8]; int32_t n; };
int32_t cfg_put(struct cfg_table *t, const uint8_t *key, size_t kn, const uint8_t *val, size_t vn);
#endif
