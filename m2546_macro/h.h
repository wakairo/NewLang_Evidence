#include <stdint.h>
#include <stddef.h>
#define first_m(p) ((uint8_t)(*(p) + 0))
#define first_cast_m(p) (*(const uint8_t *)(p))
#define first_as_arg_m(p) first_f(p)
static inline uint8_t first_f(const uint8_t *p) { return *p; }
static inline uint8_t first_w(const uint8_t *p) { return first_m(p); }
#define wide_m(p) ((uint32_t)(*(p) + 0))
static inline uint32_t wide_f(const uint32_t *p) { return *p; }
#define idx_m(p, n) ((uint8_t)((n) ? (p)[0] : 0))
