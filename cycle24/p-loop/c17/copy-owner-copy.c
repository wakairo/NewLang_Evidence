#if defined(__GNUC__) && !defined(__clang__) && (__GNUC__ < 14 || (__GNUC__ == 14 && __GNUC_MINOR__ < 2))
#error "NewLang C17 requires GCC 14.2 or later, or Clang; older GCC can miscompile valid C (PR114207)"
#endif
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

_Static_assert(sizeof(size_t) == 8, "NewLang usize target size");
_Static_assert(_Alignof(size_t) == 8, "NewLang usize target alignment");

#include <stddef.h>
typedef struct { uint8_t f0; size_t f1; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 16 && _Alignof(nl_type_10) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_10, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f1) == 8, "NewLang nominal field layout");
static void nl_fn_10(void);

static void nl_fn_10(void)
{
    const uint8_t nl_member_4 = 0;
    const size_t nl_member_6 = ((size_t)UINTMAX_C(0));
    const nl_type_10 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, };
    const nl_type_10 nl_local_1 = nl_product_2;
    (void)nl_local_1;
    nl_type_10 nl_loop_value_12;
    size_t nl_loop_carry_12 = ((size_t)UINTMAX_C(0));
    nl_type_10 nl_loop_carry_12_1 = nl_local_1;
    _Bool nl_loop_carry_12_2 = ((_Bool)0);
    for (;;) {
        const size_t nl_local_2 = nl_loop_carry_12;
        (void)nl_local_2;
        const nl_type_10 nl_local_3 = nl_loop_carry_12_1;
        (void)nl_local_3;
        const _Bool nl_local_4 = nl_loop_carry_12_2;
        (void)nl_local_4;
        const nl_type_10 nl_pattern_3 = nl_local_3;
        const uint8_t nl_local_5 = nl_pattern_3.f0;
        (void)nl_local_5;
        const size_t nl_local_6 = nl_pattern_3.f1;
        (void)nl_local_6;
        const _Bool nl_binary_8 = nl_local_2 < ((size_t)UINTMAX_C(3));
        if (nl_binary_8) {
            const size_t nl_int_4_0 = nl_local_2;
            const size_t nl_int_4_1 = ((size_t)UINTMAX_C(1));
            const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
            const size_t nl_loop_next_13_0 = nl_binary_4;
            const uint8_t nl_member_7 = nl_local_5;
            const size_t nl_int_10_0 = nl_local_2;
            const size_t nl_int_10_1 = ((size_t)UINTMAX_C(1));
            const size_t nl_binary_10 = (size_t)((uintmax_t)nl_int_10_0 + (uintmax_t)nl_int_10_1);
            const size_t nl_member_11 = nl_binary_10;
            const nl_type_10 nl_product_5 = { .f0 = nl_member_7, .f1 = nl_member_11, };
            const nl_type_10 nl_loop_next_13_1 = nl_product_5;
            const _Bool nl_loop_next_13_2 = ((_Bool)1);
            nl_loop_carry_12 = nl_loop_next_13_0;
            nl_loop_carry_12_1 = nl_loop_next_13_1;
            nl_loop_carry_12_2 = nl_loop_next_13_2;
            continue;
        } else {
            if (!(nl_local_4)) {
                fputs("NewLang: assertion failed\n", stderr);
                abort();
            }
            const uint8_t nl_member_7 = nl_local_5;
            const size_t nl_member_9 = ((size_t)UINTMAX_C(3));
            const nl_type_10 nl_product_5 = { .f0 = nl_member_7, .f1 = nl_member_9, };
            nl_loop_value_12 = nl_product_5;
            break;
        }
    }
    const nl_type_10 nl_local_2 = nl_loop_value_12;
    (void)nl_local_2;
    const nl_type_10 nl_pattern_16 = nl_local_2;
    const uint8_t nl_local_3 = nl_pattern_16.f0;
    (void)nl_local_3;
    const size_t nl_local_4 = nl_pattern_16.f1;
    (void)nl_local_4;
    const _Bool nl_binary_21 = nl_local_4 == ((size_t)UINTMAX_C(3));
    if (!(nl_binary_21)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
