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
typedef struct { uint8_t f0; uint8_t f1; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 2 && _Alignof(nl_type_10) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_10, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f1) == 1, "NewLang nominal field layout");
static uint8_t nl_fn_11(const nl_type_10 nl_local_3, const _Bool nl_local_4);
static void nl_fn_10(void);

static uint8_t nl_fn_11(const nl_type_10 nl_local_3, const _Bool nl_local_4)
{
    (void)nl_local_3;
    (void)nl_local_4;
    uint8_t nl_loop_value_4;
    nl_type_10 nl_loop_carry_4 = nl_local_3;
    _Bool nl_loop_carry_4_1 = nl_local_4;
    for (;;) {
        const nl_type_10 nl_local_5 = nl_loop_carry_4;
        (void)nl_local_5;
        const _Bool nl_local_6 = nl_loop_carry_4_1;
        (void)nl_local_6;
        const nl_type_10 nl_pattern_3 = nl_local_5;
        const uint8_t nl_local_7 = nl_pattern_3.f0;
        (void)nl_local_7;
        const uint8_t nl_local_8 = nl_pattern_3.f1;
        (void)nl_local_8;
        if (nl_local_6) {
            const uint8_t nl_member_4 = nl_local_7;
            const uint8_t nl_member_6 = 42;
            const nl_type_10 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, };
            const nl_type_10 nl_loop_next_8_0 = nl_product_2;
            const _Bool nl_loop_next_8_1 = ((_Bool)0);
            nl_loop_carry_4 = nl_loop_next_8_0;
            nl_loop_carry_4_1 = nl_loop_next_8_1;
            continue;
        } else {
            nl_loop_value_4 = nl_local_8;
            break;
        }
    }
    return nl_loop_value_4;
}

static void nl_fn_10(void)
{
    const uint8_t nl_member_4 = 0;
    const uint8_t nl_member_6 = 7;
    const nl_type_10 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, };
    const nl_type_10 nl_local_1 = nl_product_2;
    (void)nl_local_1;
    const uint8_t nl_member_11 = 0;
    const uint8_t nl_member_13 = 7;
    const nl_type_10 nl_product_9 = { .f0 = nl_member_11, .f1 = nl_member_13, };
    const nl_type_10 nl_local_2 = nl_product_9;
    (void)nl_local_2;
    const nl_type_10 nl_actual_16_0 = nl_local_1;
    const _Bool nl_actual_16_1 = ((_Bool)0);
    const uint8_t nl_call_16 = nl_fn_11(nl_actual_16_0, nl_actual_16_1);
    const uint8_t nl_local_5 = nl_call_16;
    (void)nl_local_5;
    const nl_type_10 nl_actual_21_0 = nl_local_2;
    const _Bool nl_actual_21_1 = ((_Bool)1);
    const uint8_t nl_call_21 = nl_fn_11(nl_actual_21_0, nl_actual_21_1);
    const uint8_t nl_local_8 = nl_call_21;
    (void)nl_local_8;
    const uint8_t nl_int_28_0 = nl_local_5;
    const uint8_t nl_int_28_1 = 7;
    const _Bool nl_binary_28 = (_Bool)((uintmax_t)nl_int_28_0 == (uintmax_t)nl_int_28_1);
    _Bool nl_if_value_1_29;
    if (nl_binary_28) {
        const uint8_t nl_int_4_0 = nl_local_8;
        const uint8_t nl_int_4_1 = 42;
        const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 == (uintmax_t)nl_int_4_1);
        nl_if_value_1_29 = nl_binary_4;
    } else {
        nl_if_value_1_29 = 0;
    }
    if (!(nl_if_value_1_29)) {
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
