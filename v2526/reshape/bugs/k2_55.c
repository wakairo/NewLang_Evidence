/* 55: K2。番号が意味を持つ時だけ返す。戻り：結果を捨てて番号を使う */
#include <stdbool.h>
#include <stdint.h>
struct fn { bool getter, setter; uint16_t index; };
__attribute__((warn_unused_result)) static bool property_index(const struct fn *f, uint16_t *i) { if (!f->getter && !f->setter) return false; *i = f->index; return true; }
int property(const struct fn *f, const int *props) { uint16_t i = 0; property_index(f, &i); return props[i]; }
