#include <inttypes.h>
#include <stdio.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

_Static_assert(sizeof(size_t) == 8, "NewLang usize target size");
_Static_assert(_Alignof(size_t) == 8, "NewLang usize target alignment");

#include <stddef.h>
typedef struct { uint8_t f0; size_t f1; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 16 && _Alignof(nl_type_10) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_10, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f1) == 8, "NewLang nominal field layout");
static _Bool nl_fn_12(const size_t nl_local_7, const size_t nl_local_8);
static nl_type_10 nl_fn_10(const nl_type_10 nl_local_13, const nl_type_10 nl_local_14, const _Bool nl_local_15);
static void nl_fn_11(void);

static _Bool nl_fn_12(const size_t nl_local_7, const size_t nl_local_8)
{
    (void)nl_local_7;
    (void)nl_local_8;
    const _Bool nl_binary_4 = nl_local_7 < nl_local_8;
    return nl_binary_4;
}

static nl_type_10 nl_fn_10(const nl_type_10 nl_local_13, const nl_type_10 nl_local_14, const _Bool nl_local_15)
{
    (void)nl_local_13;
    (void)nl_local_14;
    (void)nl_local_15;
    nl_type_10 nl_if_value_1_3;
    if (nl_local_15) {
        nl_if_value_1_3 = nl_local_13;
    } else {
        nl_if_value_1_3 = nl_local_14;
    }
    return nl_if_value_1_3;
}

static void nl_fn_11(void)
{
    const uint8_t nl_member_4 = 19;
    const size_t nl_member_6 = ((size_t)UINTMAX_C(513));
    const nl_type_10 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, };
    const nl_type_10 nl_local_1 = nl_product_2;
    (void)nl_local_1;
    const uint8_t nl_member_11 = 19;
    const size_t nl_member_13 = ((size_t)UINTMAX_C(887));
    const nl_type_10 nl_product_9 = { .f0 = nl_member_11, .f1 = nl_member_13, };
    const nl_type_10 nl_local_2 = nl_product_9;
    (void)nl_local_2;
    const uint8_t nl_local_3 = nl_local_1.f0;
fprintf(stderr, "R10 %s %ju\n", "initial_low_tag", (uintmax_t)(nl_local_3));
    (void)nl_local_3;
    const size_t nl_local_4 = nl_local_1.f1;
fprintf(stderr, "R10 %s %ju\n", "initial_low_quantity", (uintmax_t)(nl_local_4));
    (void)nl_local_4;
    const uint8_t nl_local_5 = nl_local_2.f0;
fprintf(stderr, "R10 %s %ju\n", "initial_high_tag", (uintmax_t)(nl_local_5));
    (void)nl_local_5;
    const size_t nl_local_6 = nl_local_2.f1;
fprintf(stderr, "R10 %s %ju\n", "initial_high_quantity", (uintmax_t)(nl_local_6));
    (void)nl_local_6;
    const size_t nl_actual_28_0 = ((size_t)UINTMAX_C(2));
    const size_t nl_actual_28_1 = ((size_t)UINTMAX_C(3));
    const _Bool nl_call_28 = nl_fn_12(nl_actual_28_0, nl_actual_28_1);
    const _Bool nl_local_9 = nl_call_28;
fprintf(stderr, "R10 %s %ju\n", "true_choice", (uintmax_t)(nl_local_9));
    (void)nl_local_9;
    const size_t nl_actual_33_0 = ((size_t)UINTMAX_C(3));
    const size_t nl_actual_33_1 = ((size_t)UINTMAX_C(2));
    const _Bool nl_call_33 = nl_fn_12(nl_actual_33_0, nl_actual_33_1);
    const _Bool nl_local_12 = nl_call_33;
fprintf(stderr, "R10 %s %ju\n", "false_choice", (uintmax_t)(nl_local_12));
    (void)nl_local_12;
    const nl_type_10 nl_actual_38_0 = nl_local_1;
    const nl_type_10 nl_actual_38_1 = nl_local_2;
    const _Bool nl_actual_38_2 = nl_local_9;
    const nl_type_10 nl_call_38 = nl_fn_10(nl_actual_38_0, nl_actual_38_1, nl_actual_38_2);
    const nl_type_10 nl_local_16 = nl_call_38;
    (void)nl_local_16;
    const nl_type_10 nl_pattern_45 = nl_local_16;
    const uint8_t nl_local_17 = nl_pattern_45.f0;
fprintf(stderr, "R10 %s %ju\n", "tag", (uintmax_t)(nl_local_17));
    (void)nl_local_17;
    const size_t nl_local_18 = nl_pattern_45.f1;
fprintf(stderr, "R10 %s %ju\n", "quantity", (uintmax_t)(nl_local_18));
    (void)nl_local_18;
    const nl_type_10 nl_actual_48_0 = nl_local_1;
    const nl_type_10 nl_actual_48_1 = nl_local_2;
    const _Bool nl_actual_48_2 = nl_local_12;
    const nl_type_10 nl_call_48 = nl_fn_10(nl_actual_48_0, nl_actual_48_1, nl_actual_48_2);
    const nl_type_10 nl_local_22 = nl_call_48;
    (void)nl_local_22;
    const uint8_t nl_local_23 = nl_local_22.f0;
fprintf(stderr, "R10 %s %ju\n", "other_tag", (uintmax_t)(nl_local_23));
    (void)nl_local_23;
    const size_t nl_local_24 = nl_local_22.f1;
fprintf(stderr, "R10 %s %ju\n", "other_quantity", (uintmax_t)(nl_local_24));
    (void)nl_local_24;
    const uint8_t nl_local_25 = nl_local_1.f0;
fprintf(stderr, "R10 %s %ju\n", "final_low_tag", (uintmax_t)(nl_local_25));
    (void)nl_local_25;
    const size_t nl_local_26 = nl_local_1.f1;
fprintf(stderr, "R10 %s %ju\n", "final_low_quantity", (uintmax_t)(nl_local_26));
    (void)nl_local_26;
    const uint8_t nl_local_27 = nl_local_2.f0;
fprintf(stderr, "R10 %s %ju\n", "final_high_tag", (uintmax_t)(nl_local_27));
    (void)nl_local_27;
    const size_t nl_local_28 = nl_local_2.f1;
fprintf(stderr, "R10 %s %ju\n", "final_high_quantity", (uintmax_t)(nl_local_28));
    (void)nl_local_28;
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
