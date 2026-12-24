#if defined(__GNUC__) && !defined(__clang__) && (__GNUC__ < 14 || (__GNUC__ == 14 && __GNUC_MINOR__ < 2))
#error "NewLang C17 requires GCC 14.2 or later, or Clang; older GCC can miscompile valid C (PR114207)"
#endif
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdlib.h>
#include <stddef.h>
typedef struct { uintptr_t f0, f1; } nl_grant_bundle;
/* Preserve actual allocator outcomes through host optimization. */
static void *(*volatile nl_allocate_one)(size_t) = malloc;
static void (*volatile nl_release_one)(void *) = free;
typedef struct { uint8_t f0; uint8_t f1; uint8_t f2; uint8_t f3; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 4 && _Alignof(nl_type_11) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_11, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_11, f1) == 1, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_11, f2) == 2, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_11, f3) == 3, "NewLang nominal field layout");
static void nl_fn_10(void);

static void nl_fn_10(void)
{
    _Static_assert(sizeof(uint32_t) == 4 && _Alignof(uint32_t) == 4 && _Alignof(max_align_t) >= 4, "grant layout");
    const uintptr_t nl_grant_2 = (uintptr_t)nl_allocate_one(sizeof(uint32_t));
    (void)nl_grant_2;
    if (!nl_grant_2) {
    } else {
        const nl_grant_bundle nl_local_2 = {nl_grant_2, nl_grant_2};
        (void)nl_local_2;
        const nl_grant_bundle nl_pattern_4 = nl_local_2;
        const uintptr_t nl_local_3 = nl_pattern_4.f0;
        (void)nl_local_3;
        const uintptr_t nl_local_4 = nl_pattern_4.f1;
        (void)nl_local_4;
        nl_release_one((void *)nl_local_3);
    }
    _Static_assert(sizeof(nl_type_11) == 4 && _Alignof(nl_type_11) == 1 && _Alignof(max_align_t) >= 1, "grant layout");
    const uintptr_t nl_grant_6 = (uintptr_t)nl_allocate_one(sizeof(nl_type_11));
    (void)nl_grant_6;
    if (!nl_grant_6) {
    } else {
        const nl_grant_bundle nl_local_3 = {nl_grant_6, nl_grant_6};
        (void)nl_local_3;
        const nl_grant_bundle nl_pattern_4 = nl_local_3;
        const uintptr_t nl_local_4 = nl_pattern_4.f0;
        (void)nl_local_4;
        const uintptr_t nl_local_5 = nl_pattern_4.f1;
        (void)nl_local_5;
        nl_release_one((void *)nl_local_4);
    }
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
