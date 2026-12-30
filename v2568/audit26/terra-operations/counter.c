#include "run.h"
#include <inttypes.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static bool active;
static uint64_t calls, mallocs, callocs, reallocs, aligneds, frees, copy_calls, copy_bytes;
static uint64_t compare_calls, scan_calls;

void __cyg_profile_func_enter(void *func, void *site) {
    (void)func; (void)site;
    if (active) ++calls;
}
void __cyg_profile_func_exit(void *func, void *site) {
    (void)func; (void)site;
}

void *__real_malloc(size_t);
void *__real_calloc(size_t, size_t);
void *__real_realloc(void *, size_t);
void *__real_aligned_alloc(size_t, size_t);
void __real_free(void *);
void *__real_memcpy(void *, const void *, size_t);
void *__real_memmove(void *, const void *, size_t);
int __real_memcmp(const void *, const void *, size_t);
int __real_strcmp(const char *, const char *);
int __real_strncmp(const char *, const char *, size_t);
void *__real_memchr(const void *, int, size_t);
size_t __real_strlen(const char *);
size_t __real_strnlen(const char *, size_t);

void *__wrap_malloc(size_t n) {
    if (active) ++mallocs;
    return __real_malloc(n);
}
void *__wrap_calloc(size_t n, size_t size) {
    if (active) ++callocs;
    return __real_calloc(n,size);
}
void *__wrap_realloc(void *p, size_t n) {
    if (active) ++reallocs;
    return __real_realloc(p,n);
}
void *__wrap_aligned_alloc(size_t alignment, size_t n) {
    if (active) ++aligneds;
    return __real_aligned_alloc(alignment,n);
}
void __wrap_free(void *p) {
    if (active && p) ++frees;
    __real_free(p);
}
void *__wrap_memcpy(void *out, const void *in, size_t n) {
    if (active) { ++copy_calls; copy_bytes += n; }
    return __real_memcpy(out,in,n);
}
void *__wrap_memmove(void *out, const void *in, size_t n) {
    if (active) { ++copy_calls; copy_bytes += n; }
    return __real_memmove(out,in,n);
}
int __wrap_memcmp(const void *a, const void *b, size_t n) {
    if (active) ++compare_calls;
    return __real_memcmp(a,b,n);
}
int __wrap_strcmp(const char *a, const char *b) {
    if (active) ++compare_calls;
    return __real_strcmp(a,b);
}
int __wrap_strncmp(const char *a, const char *b, size_t n) {
    if (active) ++compare_calls;
    return __real_strncmp(a,b,n);
}
void *__wrap_memchr(const void *p, int x, size_t n) {
    if (active) ++scan_calls;
    return __real_memchr(p,x,n);
}
size_t __wrap_strlen(const char *p) {
    if (active) ++scan_calls;
    return __real_strlen(p);
}
size_t __wrap_strnlen(const char *p, size_t n) {
    if (active) ++scan_calls;
    return __real_strnlen(p,n);
}

int main(int argc, char **argv) {
    if (argc != 2) return 2;
    FILE *file = fopen(argv[1], "rb");
    if (!file) return 2;
    uint64_t h[3];
    if (fread(h, sizeof(h[0]), 3, file) != 3) return 2;
    if (h[0] > SIZE_MAX || h[1] > SIZE_MAX) return 2;
    size_t n = (size_t)h[0], cap = (size_t)h[1];
    uint8_t *in = malloc(n ? n : 1), *want = malloc(cap ? cap : 1), *out = malloc(cap ? cap : 1);
    if (!in || !want || !out) return 2;
    if (fread(in, 1, n, file) != n || fread(want, 1, cap, file) != cap) return 2;
    fclose(file);
    memset(out, 0xA5, cap);
    size_t used = SIZE_MAX;
    active = true;
    int code = run(in, n, out, cap, &used);
    active = false;
    if (code != (int)h[2] || used != cap || memcmp(out, want, cap) != 0) return 1;
    printf("{\"calls\":%" PRIu64 ",\"malloc\":%" PRIu64 ",\"calloc\":%" PRIu64
           ",\"realloc\":%" PRIu64 ",\"aligned_alloc\":%" PRIu64 ",\"free\":%" PRIu64
           ",\"copy_calls\":%" PRIu64 ",\"copy_bytes\":%" PRIu64
           ",\"compare_library\":%" PRIu64 ",\"scan_library\":%" PRIu64 "}\n",
           calls, mallocs, callocs, reallocs, aligneds, frees, copy_calls, copy_bytes,
           compare_calls, scan_calls);
    free(in);
    free(want);
    free(out);
    return 0;
}
