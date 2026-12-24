#if defined(__GNUC__) && !defined(__clang__) && (__GNUC__ < 14 || (__GNUC__ == 14 && __GNUC_MINOR__ < 2))
#error "NewLang C17 requires GCC 14.2 or later, or Clang; older GCC can miscompile valid C (PR114207)"
#endif
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
_Static_assert(UINT16_MAX == 65535 && sizeof(uint16_t) == 2 && _Alignof(uint16_t) == 2, "NewLang requires the checked u16 target layout");
#include <stddef.h>
typedef struct { uintptr_t f0, f1; } nl_grant_bundle;
/* Preserve actual allocator outcomes through host optimization. */
static void *(*volatile nl_allocate_one)(size_t) = malloc;
static void (*volatile nl_release_one)(void *) = free;
static uint8_t nl_fn_10(void);
static void nl_fn_11(void);

static uint8_t nl_fn_10(void)
{
    uint8_t nl_match_value_1_3;
    _Static_assert(sizeof(uint8_t) == 1 && _Alignof(uint8_t) == 1 && _Alignof(max_align_t) >= 1, "grant layout");
    const uintptr_t nl_grant_3 = (uintptr_t)nl_allocate_one(sizeof(uint8_t));
    if (!nl_grant_3) {
        return 19;
    } else {
        const nl_grant_bundle nl_local_2 = {nl_grant_3, nl_grant_3};
        (void)nl_local_2;
        const nl_grant_bundle nl_pattern_4 = nl_local_2;
        const uintptr_t nl_local_3 = nl_pattern_4.f0;
        (void)nl_local_3;
        const uintptr_t nl_local_4 = nl_pattern_4.f1;
        (void)nl_local_4;
        nl_release_one((void *)nl_local_3);
        nl_match_value_1_3 = 71;
    }
    return nl_match_value_1_3;
}

static void nl_fn_11(void)
{
    uint8_t nl_match_value_1_3;
    _Static_assert(sizeof(uint16_t) == 2 && _Alignof(uint16_t) == 2 && _Alignof(max_align_t) >= 2, "grant layout");
    const uintptr_t nl_grant_3 = (uintptr_t)nl_allocate_one(sizeof(uint16_t));
    if (!nl_grant_3) {
        nl_match_value_1_3 = 19;
    } else {
        const nl_grant_bundle nl_local_1 = {nl_grant_3, nl_grant_3};
        (void)nl_local_1;
        const nl_grant_bundle nl_pattern_4 = nl_local_1;
        const uintptr_t nl_local_2 = nl_pattern_4.f0;
        (void)nl_local_2;
        const uintptr_t nl_local_3 = nl_pattern_4.f1;
        (void)nl_local_3;
        nl_release_one((void *)nl_local_2);
        nl_match_value_1_3 = 71;
    }
    const uint8_t nl_local_1 = nl_match_value_1_3;
    (void)nl_local_1;
    const uint8_t nl_call_6 = nl_fn_10();
    const uint8_t nl_local_2 = nl_call_6;
    (void)nl_local_2;
    const uint8_t nl_int_11_0 = nl_local_2;
    const uint8_t nl_int_11_1 = nl_local_1;
    const _Bool nl_binary_11 = (_Bool)((uintmax_t)nl_int_11_0 == (uintmax_t)nl_int_11_1);
    if (!(nl_binary_11)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
