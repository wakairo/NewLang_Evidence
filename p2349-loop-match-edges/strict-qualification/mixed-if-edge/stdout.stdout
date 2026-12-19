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
typedef struct { uint8_t tag; union { uint8_t variant_2; uint8_t variant_3; }; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 2 && _Alignof(nl_type_10) == 1 && offsetof(nl_type_10, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_10, variant_2) == 1 && sizeof(uint8_t) == 1 && _Alignof(uint8_t) == 1, "NewLang payload target layout");
_Static_assert(offsetof(nl_type_10, variant_3) == 1 && sizeof(uint8_t) == 1 && _Alignof(uint8_t) == 1, "NewLang payload target layout");
typedef struct { nl_type_10 elements[4]; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 8 && _Alignof(nl_type_11) == 1, "NewLang Array target layout");
typedef struct { const nl_type_10 *data; size_t length; } nl_read_span_type_11;
typedef struct { nl_type_10 *data; size_t length; } nl_write_span_type_11;
static uint8_t nl_fn_10(const nl_type_11 nl_local_2, const size_t nl_local_3, const uint8_t nl_local_4);
static void nl_fn_11(void);

static uint8_t nl_fn_10(const nl_type_11 nl_local_2, const size_t nl_local_3, const uint8_t nl_local_4)
{
    (void)nl_local_2;
    (void)nl_local_3;
    (void)nl_local_4;
    uint8_t nl_loop_value_4;
    size_t nl_loop_carry_4 = nl_local_3;
    uint8_t nl_loop_carry_4_1 = nl_local_4;
    for (;;) {
        const size_t nl_local_5 = nl_loop_carry_4;
        (void)nl_local_5;
        const uint8_t nl_local_6 = nl_loop_carry_4_1;
        (void)nl_local_6;
        nl_type_10 nl_loan_result_2;
        {
            const nl_type_11 *const nl_local_7 = &nl_local_2;
            (void)nl_local_7;
            const nl_type_11 *const nl_actual_5_0 = nl_local_7;
            const nl_read_span_type_11 nl_span_5 = { nl_actual_5_0->elements, 4 };
            (void)nl_span_5;
            const nl_read_span_type_11 nl_local_8 = nl_span_5;
            (void)nl_local_8;
            const size_t nl_int_11_0 = nl_local_5;
            const nl_read_span_type_11 nl_actual_10_0 = nl_local_8;
            const size_t nl_span_length_10 = nl_actual_10_0.length;
            const size_t nl_int_11_1 = nl_span_length_10;
            const _Bool nl_binary_11 = (_Bool)((uintmax_t)nl_int_11_0 < (uintmax_t)nl_int_11_1);
            nl_type_10 nl_if_value_3_12;
            if (nl_binary_11) {
                const nl_read_span_type_11 nl_actual_4_0 = nl_local_8;
                const size_t nl_actual_4_1 = nl_local_5;
                const nl_type_10 *const nl_span_4 = nl_actual_4_0.data + nl_actual_4_1;
                (void)nl_span_4;
                const nl_type_10 nl_read_5 = *nl_span_4;
                nl_if_value_3_12 = nl_read_5;
            } else {
                nl_type_10 nl_result_2 = {.tag = 4};
                nl_if_value_3_12 = nl_result_2;
            }
            nl_loan_result_2 = nl_if_value_3_12;
        }
        const nl_type_10 nl_local_9 = nl_loan_result_2;
        (void)nl_local_9;
        const nl_type_10 nl_local_10 = nl_local_9;
        (void)nl_local_10;
        const nl_type_10 nl_matched_2_19 = nl_local_10;
        uint8_t nl_match_value_2_19;
        if (nl_matched_2_19.tag == 1) {
            const _Bool nl_binary_4 = nl_local_5 < ((size_t)UINTMAX_C(4));
            if (nl_binary_4) {
                const size_t nl_int_4_0 = nl_local_5;
                const size_t nl_int_4_1 = ((size_t)UINTMAX_C(1));
                const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
                const size_t nl_loop_next_6_0 = nl_binary_4;
                const uint8_t nl_loop_next_6_1 = 42;
                nl_loop_carry_4 = nl_loop_next_6_0;
                nl_loop_carry_4_1 = nl_loop_next_6_1;
                continue;
            } else {
                nl_loop_value_4 = 241;
                break;
            }
        }
        else if (nl_matched_2_19.tag == 2) {
            const uint8_t nl_local_11 = nl_matched_2_19.variant_2;
            (void)nl_local_11;
            nl_loop_value_4 = nl_local_11;
            break;
        }
        else if (nl_matched_2_19.tag == 3) {
            const uint8_t nl_local_11 = nl_matched_2_19.variant_3;
            (void)nl_local_11;
            const uint8_t nl_int_4_0 = nl_local_6;
            const uint8_t nl_int_4_1 = 42;
            const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 == (uintmax_t)nl_int_4_1);
            uint8_t nl_if_value_3_5;
            if (nl_binary_4) {
                nl_if_value_3_5 = nl_local_11;
            } else {
                nl_loop_value_4 = 167;
                break;
            }
            nl_match_value_2_19 = nl_if_value_3_5;
        }
        else if (nl_matched_2_19.tag == 4) {
            nl_loop_value_4 = 229;
            break;
        }
        else { abort(); }
        const uint8_t nl_local_12 = nl_match_value_2_19;
        (void)nl_local_12;
        nl_loop_value_4 = nl_local_12;
        break;
    }
    return nl_loop_value_4;
}

static void nl_fn_11(void)
{
    nl_type_10 nl_result_3 = {.tag = 1};
    const nl_type_10 nl_element_3 = nl_result_3;
    nl_type_10 nl_result_5 = {.tag = 3, .variant_3 = 113};
    const nl_type_10 nl_element_5 = nl_result_5;
    nl_type_10 nl_result_7 = {.tag = 2, .variant_2 = 97};
    const nl_type_10 nl_element_7 = nl_result_7;
    nl_type_10 nl_result_8 = {.tag = 4};
    const nl_type_10 nl_element_8 = nl_result_8;
    const nl_type_11 nl_array_2 = { .elements = { nl_element_3, nl_element_5, nl_element_7, nl_element_8, } };
    const nl_type_11 nl_local_1 = nl_array_2;
    (void)nl_local_1;
    const nl_type_11 nl_actual_11_0 = nl_local_1;
    const size_t nl_actual_11_1 = ((size_t)UINTMAX_C(0));
    const uint8_t nl_actual_11_2 = 4;
    const uint8_t nl_call_11 = nl_fn_10(nl_actual_11_0, nl_actual_11_1, nl_actual_11_2);
    const uint8_t nl_local_5 = nl_call_11;
    (void)nl_local_5;
    const nl_type_11 nl_actual_17_0 = nl_local_1;
    const size_t nl_actual_17_1 = ((size_t)UINTMAX_C(1));
    const uint8_t nl_actual_17_2 = 4;
    const uint8_t nl_call_17 = nl_fn_10(nl_actual_17_0, nl_actual_17_1, nl_actual_17_2);
    const uint8_t nl_local_9 = nl_call_17;
    (void)nl_local_9;
    const nl_type_11 nl_actual_23_0 = nl_local_1;
    const size_t nl_actual_23_1 = ((size_t)UINTMAX_C(2));
    const uint8_t nl_actual_23_2 = 4;
    const uint8_t nl_call_23 = nl_fn_10(nl_actual_23_0, nl_actual_23_1, nl_actual_23_2);
    const uint8_t nl_local_13 = nl_call_23;
    (void)nl_local_13;
    const nl_type_11 nl_actual_29_0 = nl_local_1;
    const size_t nl_actual_29_1 = ((size_t)UINTMAX_C(3));
    const uint8_t nl_actual_29_2 = 4;
    const uint8_t nl_call_29 = nl_fn_10(nl_actual_29_0, nl_actual_29_1, nl_actual_29_2);
    const uint8_t nl_local_17 = nl_call_29;
    (void)nl_local_17;
    const nl_type_11 nl_actual_35_0 = nl_local_1;
    const size_t nl_actual_35_1 = ((size_t)UINTMAX_C(4));
    const uint8_t nl_actual_35_2 = 4;
    const uint8_t nl_call_35 = nl_fn_10(nl_actual_35_0, nl_actual_35_1, nl_actual_35_2);
    const uint8_t nl_local_21 = nl_call_35;
    (void)nl_local_21;
    const uint8_t nl_int_43_0 = nl_local_5;
    const uint8_t nl_int_43_1 = 113;
    const _Bool nl_binary_43 = (_Bool)((uintmax_t)nl_int_43_0 == (uintmax_t)nl_int_43_1);
    if (!(nl_binary_43)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_48_0 = nl_local_9;
    const uint8_t nl_int_48_1 = 167;
    const _Bool nl_binary_48 = (_Bool)((uintmax_t)nl_int_48_0 == (uintmax_t)nl_int_48_1);
    if (!(nl_binary_48)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_53_0 = nl_local_13;
    const uint8_t nl_int_53_1 = 97;
    const _Bool nl_binary_53 = (_Bool)((uintmax_t)nl_int_53_0 == (uintmax_t)nl_int_53_1);
    if (!(nl_binary_53)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_58_0 = nl_local_17;
    const uint8_t nl_int_58_1 = 229;
    const _Bool nl_binary_58 = (_Bool)((uintmax_t)nl_int_58_0 == (uintmax_t)nl_int_58_1);
    if (!(nl_binary_58)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_63_0 = nl_local_21;
    const uint8_t nl_int_63_1 = 229;
    const _Bool nl_binary_63 = (_Bool)((uintmax_t)nl_int_63_0 == (uintmax_t)nl_int_63_1);
    if (!(nl_binary_63)) {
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
