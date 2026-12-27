#include <setjmp.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "unit.h"
#ifndef AFTER
#define AFTER 1
#endif
static unsigned long long seed_ = 88172645463325252ull;
static inline unsigned rnd(unsigned n) { seed_ ^= seed_ << 13; seed_ ^= seed_ >> 7; seed_ ^= seed_ << 17; return (unsigned)(seed_ % n); }
#define CHECK(x) do { if(!(x)) { fprintf(stderr, "FAIL %s:%d: %s\n", __FILE__, __LINE__, #x); exit(1); } } while(0)
/* 確保を1回だけ失敗させる（-Wl,--wrap=malloc） */
void *__real_malloc(size_t n);
void *__wrap_malloc(size_t n);
static int fail_malloc;
void *__wrap_malloc(size_t n) { return fail_malloc ? NULL : __real_malloc(n); }
void *__real_calloc(size_t n, size_t z);
void *__wrap_calloc(size_t n, size_t z);
void *__wrap_calloc(size_t n, size_t z) { return fail_malloc ? NULL : __real_calloc(n, z); }
void *__real_realloc(void *p, size_t n);
void *__wrap_realloc(void *p, size_t n);
void *__wrap_realloc(void *p, size_t n) { return fail_malloc ? NULL : __real_realloc(p, n); }
