/* Generated from c31.nl. Change that file, not this one.
 * newlangc 0.1.0 (P0 bootstrap), sources sha256:cd890b23cc2bae621e33685e69e72c13b61344258914416d76f04501a44dc4de
 * --emit-c-library --contracts=check */
#include "c31.h"

#if defined(__GNUC__) && !defined(__clang__) && (__GNUC__ < 14 || (__GNUC__ == 14 && __GNUC_MINOR__ < 2))
#error "NewLang C17 requires GCC 14.2 or later, or Clang; older GCC can miscompile valid C (PR114207)"
#endif
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
static uint32_t nl_fn_10(const _Bool nl_local_8, const _Bool nl_local_9, const _Bool nl_local_10, const _Bool nl_local_11, const uint32_t nl_local_12, const uint32_t nl_local_13, const uint32_t nl_local_14);

static uint32_t nl_fn_10(const _Bool nl_local_8, const _Bool nl_local_9, const _Bool nl_local_10, const _Bool nl_local_11, const uint32_t nl_local_12, const uint32_t nl_local_13, const uint32_t nl_local_14)
{
    (void)nl_local_8;
    (void)nl_local_9;
    (void)nl_local_10;
    (void)nl_local_11;
    (void)nl_local_12;
    (void)nl_local_13;
    (void)nl_local_14;
    const uint32_t nl_int_4_0 = nl_local_12;
    const uint32_t nl_int_4_1 = ((uint32_t)UINTMAX_C(1000000));
    const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 > (uintmax_t)nl_int_4_1);
    if (nl_binary_4) {
        return ((uint32_t)UINTMAX_C(0));
    } else {
    }
    const uint32_t nl_int_11_0 = nl_local_13;
    const uint32_t nl_int_11_1 = ((uint32_t)UINTMAX_C(1000000));
    const _Bool nl_binary_11 = (_Bool)((uintmax_t)nl_int_11_0 > (uintmax_t)nl_int_11_1);
    if (nl_binary_11) {
        return ((uint32_t)UINTMAX_C(0));
    } else {
    }
    const uint32_t nl_int_18_0 = nl_local_14;
    const uint32_t nl_int_18_1 = ((uint32_t)UINTMAX_C(1000000));
    const _Bool nl_binary_18 = (_Bool)((uintmax_t)nl_int_18_0 > (uintmax_t)nl_int_18_1);
    if (nl_binary_18) {
        return ((uint32_t)UINTMAX_C(0));
    } else {
    }
    uint32_t nl_if_value_1_24;
    if (nl_local_8) {
        nl_if_value_1_24 = ((uint32_t)UINTMAX_C(10));
    } else {
        nl_if_value_1_24 = ((uint32_t)UINTMAX_C(1));
    }
    const uint32_t nl_local_15 = nl_if_value_1_24;
    (void)nl_local_15;
    const uint32_t nl_int_29_0 = nl_local_12;
    const uint32_t nl_int_29_1 = nl_local_13;
    const uint32_t nl_binary_29 = (uint32_t)((uintmax_t)nl_int_29_0 + (uintmax_t)nl_int_29_1);
    const uint32_t nl_local_16 = nl_binary_29;
    (void)nl_local_16;
    uint32_t nl_if_value_1_33;
    if (nl_local_9) {
        const uint32_t nl_int_4_0 = nl_local_16;
        const uint32_t nl_int_4_1 = ((uint32_t)UINTMAX_C(2));
        const uint32_t nl_binary_4 = (uint32_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
        nl_if_value_1_33 = nl_binary_4;
    } else {
        nl_if_value_1_33 = ((uint32_t)UINTMAX_C(0));
    }
    const uint32_t nl_local_17 = nl_if_value_1_33;
    (void)nl_local_17;
    uint32_t nl_if_value_1_37;
    if (nl_local_10) {
        nl_if_value_1_37 = ((uint32_t)UINTMAX_C(0));
    } else {
        nl_if_value_1_37 = ((uint32_t)UINTMAX_C(1));
    }
    const uint32_t nl_local_18 = nl_if_value_1_37;
    (void)nl_local_18;
    const uint32_t nl_int_42_0 = nl_local_15;
    const uint32_t nl_int_42_1 = nl_local_17;
    const uint32_t nl_binary_42 = (uint32_t)((uintmax_t)nl_int_42_0 + (uintmax_t)nl_int_42_1);
    const uint32_t nl_local_19 = nl_binary_42;
    (void)nl_local_19;
    const uint32_t nl_int_47_0 = nl_local_19;
    const uint32_t nl_int_47_1 = nl_local_18;
    const uint32_t nl_binary_47 = (uint32_t)((uintmax_t)nl_int_47_0 + (uintmax_t)nl_int_47_1);
    const uint32_t nl_local_20 = nl_binary_47;
    (void)nl_local_20;
    const uint32_t nl_int_52_0 = nl_local_14;
    const uint32_t nl_int_52_1 = ((uint32_t)UINTMAX_C(2));
    const uint32_t nl_binary_52 = (uint32_t)((uintmax_t)nl_int_52_0 * (uintmax_t)nl_int_52_1);
    const uint32_t nl_local_21 = nl_binary_52;
    (void)nl_local_21;
    const uint32_t nl_int_57_0 = nl_local_20;
    const uint32_t nl_int_57_1 = nl_local_21;
    const uint32_t nl_binary_57 = (uint32_t)((uintmax_t)nl_int_57_0 + (uintmax_t)nl_int_57_1);
    return nl_binary_57;
}


uint32_t blanks(bool nl_a0, bool nl_a1, bool nl_a2, bool nl_a3, uint32_t nl_a4, uint32_t nl_a5, uint32_t nl_a6)
{
    return nl_fn_10(nl_a0, nl_a1, nl_a2, nl_a3, nl_a4, nl_a5, nl_a6);
}
