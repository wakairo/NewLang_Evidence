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
typedef struct { size_t f0; uint8_t f1; uint8_t f2; } nl_type_12;
_Static_assert(sizeof(nl_type_12) == 16 && _Alignof(nl_type_12) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_12, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_12, f1) == 8, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_12, f2) == 9, "NewLang nominal field layout");
typedef struct { uint8_t tag; union { uint8_t variant_1; }; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 2 && _Alignof(nl_type_10) == 1 && offsetof(nl_type_10, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_10, variant_1) == 1 && sizeof(uint8_t) == 1 && _Alignof(uint8_t) == 1, "NewLang payload target layout");
typedef struct { uint8_t elements[4]; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 4 && _Alignof(nl_type_11) == 1, "NewLang Array target layout");
typedef struct { const uint8_t *data; size_t length; } nl_read_span_type_11;
typedef struct { uint8_t *data; size_t length; } nl_write_span_type_11;
static nl_type_10 nl_fn_10(const uint8_t nl_local_9);
static nl_type_12 nl_fn_11(const nl_type_11 nl_local_2, const size_t nl_local_3);
static void nl_fn_12(void);

static nl_type_10 nl_fn_10(const uint8_t nl_local_9)
{
    (void)nl_local_9;
    const uint8_t nl_int_4_0 = nl_local_9;
    const uint8_t nl_int_4_1 = 249;
    const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 == (uintmax_t)nl_int_4_1);
    nl_type_10 nl_if_value_1_5;
    if (nl_binary_4) {
        nl_type_10 nl_result_2 = {.tag = 2};
        nl_if_value_1_5 = nl_result_2;
    } else {
        nl_type_10 nl_result_3 = {.tag = 1, .variant_1 = nl_local_9};
        nl_if_value_1_5 = nl_result_3;
    }
    return nl_if_value_1_5;
}

static nl_type_12 nl_fn_11(const nl_type_11 nl_local_2, const size_t nl_local_3)
{
    (void)nl_local_2;
    (void)nl_local_3;
    nl_type_12 nl_loan_result_2;
    {
        const nl_type_11 *const nl_local_4 = &nl_local_2;
        (void)nl_local_4;
        const nl_type_11 *const nl_actual_5_0 = nl_local_4;
        const nl_read_span_type_11 nl_span_5 = { nl_actual_5_0->elements, 4 };
        (void)nl_span_5;
        const nl_read_span_type_11 nl_local_5 = nl_span_5;
        (void)nl_local_5;
        const nl_read_span_type_11 nl_actual_9_0 = nl_local_5;
        const size_t nl_span_length_9 = nl_actual_9_0.length;
        const size_t nl_local_6 = nl_span_length_9;
        (void)nl_local_6;
        size_t nl_loop_value_13;
        size_t nl_loop_carry_13 = nl_local_3;
        for (;;) {
            const size_t nl_local_7 = nl_loop_carry_13;
            (void)nl_local_7;
            const _Bool nl_binary_4 = nl_local_7 < nl_local_6;
            if (nl_binary_4) {
                const nl_read_span_type_11 nl_actual_4_0 = nl_local_5;
                const size_t nl_actual_4_1 = nl_local_7;
                const uint8_t *const nl_span_4 = nl_actual_4_0.data + nl_actual_4_1;
                (void)nl_span_4;
                const uint8_t nl_read_5 = *nl_span_4;
                const uint8_t nl_local_8 = nl_read_5;
                (void)nl_local_8;
                const uint8_t nl_int_10_0 = nl_local_8;
                const uint8_t nl_int_10_1 = 0;
                const _Bool nl_binary_10 = (_Bool)((uintmax_t)nl_int_10_0 == (uintmax_t)nl_int_10_1);
                if (nl_binary_10) {
                    const size_t nl_int_4_0 = nl_local_7;
                    const size_t nl_int_4_1 = ((size_t)UINTMAX_C(1));
                    const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
                    const size_t nl_loop_next_5_0 = nl_binary_4;
                    nl_loop_carry_13 = nl_loop_next_5_0;
                    continue;
                } else {
                    nl_loop_value_13 = nl_local_7;
                    break;
                }
            } else {
                nl_loop_value_13 = nl_local_7;
                break;
            }
        }
        const size_t nl_local_7 = nl_loop_value_13;
        (void)nl_local_7;
        const _Bool nl_binary_18 = nl_local_7 < nl_local_6;
        nl_type_12 nl_if_value_2_19;
        if (nl_binary_18) {
            const nl_read_span_type_11 nl_actual_4_0 = nl_local_5;
            const size_t nl_actual_4_1 = nl_local_7;
            const uint8_t *const nl_span_4 = nl_actual_4_0.data + nl_actual_4_1;
            (void)nl_span_4;
            const uint8_t nl_read_5 = *nl_span_4;
            const uint8_t nl_local_8 = nl_read_5;
            (void)nl_local_8;
            const uint8_t nl_actual_8_0 = nl_local_8;
            const nl_type_10 nl_call_8 = nl_fn_10(nl_actual_8_0);
            const nl_type_10 nl_local_10 = nl_call_8;
            (void)nl_local_10;
            const nl_type_10 nl_matched_3_13 = nl_local_10;
            nl_type_12 nl_match_value_3_13;
            switch (nl_matched_3_13.tag) {
            case 1: {
                const uint8_t nl_local_11 = nl_matched_3_13.variant_1;
                (void)nl_local_11;
                const size_t nl_int_4_0 = nl_local_7;
                const size_t nl_int_4_1 = ((size_t)UINTMAX_C(1));
                const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
                const size_t nl_local_12 = nl_binary_4;
                (void)nl_local_12;
                const size_t nl_member_9 = nl_local_12;
                const uint8_t nl_member_11 = nl_local_11;
                const uint8_t nl_member_13 = 1;
                const nl_type_12 nl_product_7 = { .f0 = nl_member_9, .f1 = nl_member_11, .f2 = nl_member_13, };
                nl_match_value_3_13 = nl_product_7;
                break;
            }
            case 2: {
                const size_t nl_member_4 = nl_local_7;
                const uint8_t nl_member_6 = 0;
                const uint8_t nl_member_8 = 2;
                const nl_type_12 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, .f2 = nl_member_8, };
                nl_match_value_3_13 = nl_product_2;
                break;
            }
            default: abort();
            }
            nl_if_value_2_19 = nl_match_value_3_13;
        } else {
            const size_t nl_member_4 = nl_local_7;
            const uint8_t nl_member_6 = 0;
            const uint8_t nl_member_8 = 0;
            const nl_type_12 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, .f2 = nl_member_8, };
            nl_if_value_2_19 = nl_product_2;
        }
        nl_loan_result_2 = nl_if_value_2_19;
    }
    const nl_type_12 nl_local_8 = nl_loan_result_2;
    (void)nl_local_8;
    return nl_local_8;
}

static void nl_fn_12(void)
{
    const uint8_t nl_element_3 = 0;
    const uint8_t nl_element_4 = 173;
    const uint8_t nl_element_5 = 249;
    const uint8_t nl_element_6 = 61;
    const nl_type_11 nl_array_2 = { .elements = { nl_element_3, nl_element_4, nl_element_5, nl_element_6, } };
    const nl_type_11 nl_local_1 = nl_array_2;
    (void)nl_local_1;
    const nl_type_11 nl_actual_9_0 = nl_local_1;
    const size_t nl_actual_9_1 = ((size_t)UINTMAX_C(0));
    const nl_type_12 nl_call_9 = nl_fn_11(nl_actual_9_0, nl_actual_9_1);
    const nl_type_12 nl_local_9 = nl_call_9;
    (void)nl_local_9;
    const nl_type_11 nl_actual_14_0 = nl_local_1;
    const size_t nl_actual_14_1 = ((size_t)UINTMAX_C(4));
    const nl_type_12 nl_call_14 = nl_fn_11(nl_actual_14_0, nl_actual_14_1);
    const nl_type_12 nl_local_17 = nl_call_14;
    (void)nl_local_17;
    const nl_type_11 nl_actual_19_0 = nl_local_1;
    const size_t nl_actual_19_1 = ((size_t)UINTMAX_C(2));
    const nl_type_12 nl_call_19 = nl_fn_11(nl_actual_19_0, nl_actual_19_1);
    const nl_type_12 nl_local_25 = nl_call_19;
    (void)nl_local_25;
    const nl_type_11 nl_actual_24_0 = nl_local_1;
    const size_t nl_actual_24_1 = ((size_t)UINTMAX_C(3));
    const nl_type_12 nl_call_24 = nl_fn_11(nl_actual_24_0, nl_actual_24_1);
    const nl_type_12 nl_local_33 = nl_call_24;
    (void)nl_local_33;
    const size_t nl_int_31_0 = nl_local_9.f0;
    const size_t nl_int_31_1 = ((size_t)UINTMAX_C(2));
    const _Bool nl_binary_31 = (_Bool)((uintmax_t)nl_int_31_0 == (uintmax_t)nl_int_31_1);
    if (!(nl_binary_31)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_36_0 = nl_local_9.f1;
    const uint8_t nl_int_36_1 = 173;
    const _Bool nl_binary_36 = (_Bool)((uintmax_t)nl_int_36_0 == (uintmax_t)nl_int_36_1);
    if (!(nl_binary_36)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_41_0 = nl_local_9.f2;
    const uint8_t nl_int_41_1 = 1;
    const _Bool nl_binary_41 = (_Bool)((uintmax_t)nl_int_41_0 == (uintmax_t)nl_int_41_1);
    if (!(nl_binary_41)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const size_t nl_int_46_0 = nl_local_17.f0;
    const size_t nl_int_46_1 = ((size_t)UINTMAX_C(4));
    const _Bool nl_binary_46 = (_Bool)((uintmax_t)nl_int_46_0 == (uintmax_t)nl_int_46_1);
    if (!(nl_binary_46)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_51_0 = nl_local_17.f1;
    const uint8_t nl_int_51_1 = 0;
    const _Bool nl_binary_51 = (_Bool)((uintmax_t)nl_int_51_0 == (uintmax_t)nl_int_51_1);
    if (!(nl_binary_51)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_56_0 = nl_local_17.f2;
    const uint8_t nl_int_56_1 = 0;
    const _Bool nl_binary_56 = (_Bool)((uintmax_t)nl_int_56_0 == (uintmax_t)nl_int_56_1);
    if (!(nl_binary_56)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const size_t nl_int_61_0 = nl_local_25.f0;
    const size_t nl_int_61_1 = ((size_t)UINTMAX_C(2));
    const _Bool nl_binary_61 = (_Bool)((uintmax_t)nl_int_61_0 == (uintmax_t)nl_int_61_1);
    if (!(nl_binary_61)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_66_0 = nl_local_25.f1;
    const uint8_t nl_int_66_1 = 0;
    const _Bool nl_binary_66 = (_Bool)((uintmax_t)nl_int_66_0 == (uintmax_t)nl_int_66_1);
    if (!(nl_binary_66)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_71_0 = nl_local_25.f2;
    const uint8_t nl_int_71_1 = 2;
    const _Bool nl_binary_71 = (_Bool)((uintmax_t)nl_int_71_0 == (uintmax_t)nl_int_71_1);
    if (!(nl_binary_71)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const size_t nl_int_76_0 = nl_local_33.f0;
    const size_t nl_int_76_1 = ((size_t)UINTMAX_C(4));
    const _Bool nl_binary_76 = (_Bool)((uintmax_t)nl_int_76_0 == (uintmax_t)nl_int_76_1);
    if (!(nl_binary_76)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_81_0 = nl_local_33.f1;
    const uint8_t nl_int_81_1 = 61;
    const _Bool nl_binary_81 = (_Bool)((uintmax_t)nl_int_81_0 == (uintmax_t)nl_int_81_1);
    if (!(nl_binary_81)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_86_0 = nl_local_33.f2;
    const uint8_t nl_int_86_1 = 1;
    const _Bool nl_binary_86 = (_Bool)((uintmax_t)nl_int_86_0 == (uintmax_t)nl_int_86_1);
    if (!(nl_binary_86)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    return;
}

int main(void)
{
    nl_fn_12();
    return 0;
}
