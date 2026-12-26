#include <stdint.h>
#include <stddef.h>
#include <stdbool.h>
typedef enum { UNDEF = 0, OBJ = 1, ARR = 2, STR = 4, PRIM = 8 } kind_t;
typedef enum { NEG = -1, ZERO } sk_t;
typedef struct tok { kind_t type; int start; int end; int size; } tok_t;
typedef struct { kind_t type; int start; int end; int size; int parent; } tokp_t;
struct hid { uint8_t a; uint8_t hidden; uint32_t b; };
struct tail { uint32_t b; uint8_t a; uint8_t hidden; };
struct pf { size_t n; void *p; };
struct up { size_t n; uintptr_t p; };
struct un { size_t n; union { uint64_t a; void *p; }; };
struct bf { uint32_t a : 3; uint32_t b; };
struct vol { uint32_t a; volatile uint32_t b; };
struct __attribute__((packed)) pk { uint8_t a; uint32_t b; };
struct al { uint32_t a; uint32_t b; } __attribute__((aligned(64)));
struct flex { uint32_t n; uint32_t d[]; };
struct arr { uint32_t n; uint32_t d[1]; };
struct ll { long long a; };
struct ch { char a; signed char b; unsigned char c; };
struct sk { sk_t a; };
struct bo { bool a; uint32_t b; };
struct fl { float a; };
struct at { _Atomic uint32_t a; };
struct order { uint32_t b; uint32_t a; };
struct uonly { union { uint64_t a; void *p; }; };
struct flex0 { uint32_t n; uint32_t d[0]; };
