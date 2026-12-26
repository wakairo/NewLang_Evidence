#include "ext.h"
int32_t cfg_put(struct cfg_table *t, const uint8_t *key, size_t kn, const uint8_t *val, size_t vn) {
  if (kn > 7 || vn > 7) return -7;
  for (size_t i = 0; i < kn; i++) t->key[i] = (char)key[i];
  t->key[kn] = 0;
  for (size_t i = 0; i < vn; i++) t->val[i] = (char)val[i];
  t->val[vn] = 0;
  return ++t->n;
}
