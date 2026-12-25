#if defined(__GNUC__) && !defined(__clang__) && (__GNUC__ < 14 || (__GNUC__ == 14 && __GNUC_MINOR__ < 2))
#error "NewLang C17 requires GCC 14.2 or later, or Clang; older GCC can miscompile valid C (PR114207)"
#endif
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
static uint32_t pank_blanks(const _Bool nl_local_1, const _Bool nl_local_2, const _Bool nl_local_3, const _Bool nl_local_4, const uint32_t nl_local_5, const uint32_t nl_local_6, const uint32_t nl_local_7);

static uint32_t pank_blanks(const _Bool nl_local_1, const _Bool nl_local_2, const _Bool nl_local_3, const _Bool nl_local_4, const uint32_t nl_local_5, const uint32_t nl_local_6, const uint32_t nl_local_7)
{
    (void)nl_local_1;
    (void)nl_local_2;
    (void)nl_local_3;
    (void)nl_local_4;
    (void)nl_local_5;
    (void)nl_local_6;
    (void)nl_local_7;
    const uint32_t nl_int_4_0 = nl_local_5;
    const uint32_t nl_int_4_1 = ((uint32_t)UINTMAX_C(1000000));
    const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 > (uintmax_t)nl_int_4_1);
    if (nl_binary_4) {
        return ((uint32_t)UINTMAX_C(0));
    } else {
    }
    const uint32_t nl_int_11_0 = nl_local_6;
    const uint32_t nl_int_11_1 = ((uint32_t)UINTMAX_C(1000000));
    const _Bool nl_binary_11 = (_Bool)((uintmax_t)nl_int_11_0 > (uintmax_t)nl_int_11_1);
    if (nl_binary_11) {
        return ((uint32_t)UINTMAX_C(0));
    } else {
    }
    const uint32_t nl_int_18_0 = nl_local_7;
    const uint32_t nl_int_18_1 = ((uint32_t)UINTMAX_C(1000000));
    const _Bool nl_binary_18 = (_Bool)((uintmax_t)nl_int_18_0 > (uintmax_t)nl_int_18_1);
    if (nl_binary_18) {
        return ((uint32_t)UINTMAX_C(0));
    } else {
    }
    uint32_t nl_if_value_1_24;
    if (nl_local_1) {
        nl_if_value_1_24 = ((uint32_t)UINTMAX_C(10));
    } else {
        nl_if_value_1_24 = ((uint32_t)UINTMAX_C(1));
    }
    const uint32_t nl_local_8 = nl_if_value_1_24;
    (void)nl_local_8;
    const uint32_t nl_int_29_0 = nl_local_5;
    const uint32_t nl_int_29_1 = nl_local_6;
    const uint32_t nl_binary_29 = (uint32_t)((uintmax_t)nl_int_29_0 + (uintmax_t)nl_int_29_1);
    const uint32_t nl_local_9 = nl_binary_29;
    (void)nl_local_9;
    uint32_t nl_if_value_1_33;
    if (nl_local_2) {
        const uint32_t nl_int_4_0 = nl_local_9;
        const uint32_t nl_int_4_1 = ((uint32_t)UINTMAX_C(2));
        const uint32_t nl_binary_4 = (uint32_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
        nl_if_value_1_33 = nl_binary_4;
    } else {
        nl_if_value_1_33 = ((uint32_t)UINTMAX_C(0));
    }
    const uint32_t nl_local_10 = nl_if_value_1_33;
    (void)nl_local_10;
    uint32_t nl_if_value_1_37;
    if (nl_local_3) {
        nl_if_value_1_37 = ((uint32_t)UINTMAX_C(0));
    } else {
        nl_if_value_1_37 = ((uint32_t)UINTMAX_C(1));
    }
    const uint32_t nl_local_11 = nl_if_value_1_37;
    (void)nl_local_11;
    const uint32_t nl_int_42_0 = nl_local_8;
    const uint32_t nl_int_42_1 = nl_local_10;
    const uint32_t nl_binary_42 = (uint32_t)((uintmax_t)nl_int_42_0 + (uintmax_t)nl_int_42_1);
    const uint32_t nl_local_12 = nl_binary_42;
    (void)nl_local_12;
    const uint32_t nl_int_47_0 = nl_local_12;
    const uint32_t nl_int_47_1 = nl_local_11;
    const uint32_t nl_binary_47 = (uint32_t)((uintmax_t)nl_int_47_0 + (uintmax_t)nl_int_47_1);
    const uint32_t nl_local_13 = nl_binary_47;
    (void)nl_local_13;
    const uint32_t nl_int_52_0 = nl_local_7;
    const uint32_t nl_int_52_1 = ((uint32_t)UINTMAX_C(2));
    const uint32_t nl_binary_52 = (uint32_t)((uintmax_t)nl_int_52_0 * (uintmax_t)nl_int_52_1);
    const uint32_t nl_local_14 = nl_binary_52;
    (void)nl_local_14;
    const uint32_t nl_int_57_0 = nl_local_13;
    const uint32_t nl_int_57_1 = nl_local_14;
    const uint32_t nl_binary_57 = (uint32_t)((uintmax_t)nl_int_57_0 + (uintmax_t)nl_int_57_1);
    return nl_binary_57;
}


