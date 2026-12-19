#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
typedef struct { uint8_t f0; uint32_t f1; } nl_type_12;
_Static_assert(sizeof(nl_type_12) == 8 && _Alignof(nl_type_12) == 4, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_12, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_12, f1) == 4, "NewLang nominal field layout");
typedef struct { uint8_t tag; union { nl_type_12 variant_1; uint8_t variant_2; }; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 12 && _Alignof(nl_type_11) == 4 && offsetof(nl_type_11, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_11, variant_1) == 4 && sizeof(nl_type_12) == 8 && _Alignof(nl_type_12) == 4, "NewLang payload target layout");
_Static_assert(offsetof(nl_type_11, variant_2) == 4 && sizeof(uint8_t) == 1 && _Alignof(uint8_t) == 1, "NewLang payload target layout");
static nl_type_11 nl_fn_10(const uint8_t nl_local_1);
static void nl_fn_12(const nl_type_11 nl_local_2, const uint8_t nl_local_3, const uint32_t nl_local_4);
static void nl_fn_11(void);

static nl_type_11 nl_fn_10(const uint8_t nl_local_1)
{
    (void)nl_local_1;
    const uint8_t nl_int_4_0 = nl_local_1;
    const uint8_t nl_int_4_1 = 4;
    const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 > (uintmax_t)nl_int_4_1);
    nl_type_11 nl_if_value_1_5;
    if (nl_binary_4) {
        nl_type_11 nl_result_3 = {.tag = 2, .variant_2 = nl_local_1};
        nl_if_value_1_5 = nl_result_3;
    } else {
        const uint32_t nl_local_2 = (uint32_t)nl_local_1;
        (void)nl_local_2;
        uint32_t nl_loop_value_7;
        uint32_t nl_loop_carry_7 = ((uint32_t)UINTMAX_C(0));
        for (;;) {
            const uint32_t nl_local_3 = nl_loop_carry_7;
            (void)nl_local_3;
            const uint32_t nl_int_4_0 = nl_local_3;
            const uint32_t nl_int_4_1 = nl_local_2;
            const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 == (uintmax_t)nl_int_4_1);
            if (nl_binary_4) {
                nl_loop_value_7 = nl_local_3;
                break;
            } else {
                const uint32_t nl_int_4_0 = nl_local_3;
                const uint32_t nl_int_4_1 = ((uint32_t)UINTMAX_C(4));
                const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 < (uintmax_t)nl_int_4_1);
                if (nl_binary_4) {
                    const uint32_t nl_int_4_0 = nl_local_3;
                    const uint32_t nl_int_4_1 = ((uint32_t)UINTMAX_C(1));
                    const uint32_t nl_binary_4 = (uint32_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
                    const uint32_t nl_loop_next_5_0 = nl_binary_4;
                    nl_loop_carry_7 = nl_loop_next_5_0;
                    continue;
                } else {
                    nl_loop_value_7 = nl_local_3;
                    break;
                }
            }
        }
        const uint32_t nl_local_3 = nl_loop_value_7;
        (void)nl_local_3;
        const uint8_t nl_member_12 = nl_local_1;
        const uint32_t nl_member_14 = nl_local_3;
        const nl_type_12 nl_product_10 = { .f0 = nl_member_12, .f1 = nl_member_14, };
        nl_type_11 nl_result_15 = {.tag = 1, .variant_1 = nl_product_10};
        nl_if_value_1_5 = nl_result_15;
    }
    return nl_if_value_1_5;
}

static void nl_fn_12(const nl_type_11 nl_local_2, const uint8_t nl_local_3, const uint32_t nl_local_4)
{
    (void)nl_local_2;
    (void)nl_local_3;
    (void)nl_local_4;
    const nl_type_11 nl_matched_1_3 = nl_local_2;
    switch (nl_matched_1_3.tag) {
    case 1: {
        const nl_type_12 nl_local_5 = nl_matched_1_3.variant_1;
        (void)nl_local_5;
        const uint8_t nl_int_4_0 = nl_local_5.f0;
        const uint8_t nl_int_4_1 = nl_local_3;
        const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 == (uintmax_t)nl_int_4_1);
        if (!(nl_binary_4)) {
            fputs("NewLang: assertion failed\n", stderr);
            abort();
        }
        const uint32_t nl_int_9_0 = nl_local_5.f1;
        const uint32_t nl_int_9_1 = nl_local_4;
        const _Bool nl_binary_9 = (_Bool)((uintmax_t)nl_int_9_0 == (uintmax_t)nl_int_9_1);
        if (!(nl_binary_9)) {
            fputs("NewLang: assertion failed\n", stderr);
            abort();
        }
        break;
    }
    case 2: {
        const uint8_t nl_local_5 = nl_matched_1_3.variant_2;
        (void)nl_local_5;
        const uint8_t nl_int_4_0 = nl_local_5;
        const uint8_t nl_int_4_1 = nl_local_3;
        const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 == (uintmax_t)nl_int_4_1);
        if (!(nl_binary_4)) {
            fputs("NewLang: assertion failed\n", stderr);
            abort();
        }
        const uint32_t nl_int_9_0 = nl_local_4;
        const uint32_t nl_int_9_1 = ((uint32_t)UINTMAX_C(99));
        const _Bool nl_binary_9 = (_Bool)((uintmax_t)nl_int_9_0 == (uintmax_t)nl_int_9_1);
        if (!(nl_binary_9)) {
            fputs("NewLang: assertion failed\n", stderr);
            abort();
        }
        break;
    }
    default: abort();
    }
    return;
}

static void nl_fn_11(void)
{
    const uint8_t nl_actual_3_0 = 0;
    const nl_type_11 nl_call_3 = nl_fn_10(nl_actual_3_0);
    const nl_type_11 nl_actual_2_0 = nl_call_3;
    const uint8_t nl_actual_2_1 = 0;
    const uint32_t nl_actual_2_2 = ((uint32_t)UINTMAX_C(0));
    nl_fn_12(nl_actual_2_0, nl_actual_2_1, nl_actual_2_2);
    const uint8_t nl_actual_9_0 = 4;
    const nl_type_11 nl_call_9 = nl_fn_10(nl_actual_9_0);
    const nl_type_11 nl_actual_8_0 = nl_call_9;
    const uint8_t nl_actual_8_1 = 4;
    const uint32_t nl_actual_8_2 = ((uint32_t)UINTMAX_C(4));
    nl_fn_12(nl_actual_8_0, nl_actual_8_1, nl_actual_8_2);
    const uint8_t nl_actual_15_0 = 5;
    const nl_type_11 nl_call_15 = nl_fn_10(nl_actual_15_0);
    const nl_type_11 nl_actual_14_0 = nl_call_15;
    const uint8_t nl_actual_14_1 = 5;
    const uint32_t nl_actual_14_2 = ((uint32_t)UINTMAX_C(99));
    nl_fn_12(nl_actual_14_0, nl_actual_14_1, nl_actual_14_2);
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
