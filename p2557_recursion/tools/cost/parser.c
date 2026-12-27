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
_Static_assert(sizeof(_Bool) == 1 && _Alignof(_Bool) == 1, "NewLang bool target layout");
typedef struct { size_t f0; _Bool f1; } nl_type_12;
_Static_assert(sizeof(nl_type_12) == 16 && _Alignof(nl_type_12) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_12, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_12, f1) == 8, "NewLang nominal field layout");
typedef struct { uint8_t elements[7]; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 7 && _Alignof(nl_type_11) == 1, "NewLang Array target layout");
typedef struct { const uint8_t *data; size_t length; } nl_read_span_type_6;
typedef struct { uint8_t *data; size_t length; } nl_write_span_type_6;
#ifndef NEWLANG_RECURSION_LIMIT
#define NEWLANG_RECURSION_LIMIT 1000
#endif
static _Noreturn void nl_recursion_limit(void)
{
    fputs("NewLang: recursion limit reached\n", stderr);
    abort();
}
enum { nl_depth_10 = 0 };
static void nl_fn_11(void);
static uint32_t nl_fn_10(const unsigned nl_depth_10, const nl_read_span_type_6 nl_local_12, nl_type_12 *const nl_local_13, const size_t nl_local_14);
static uint32_t nl_fn_12(const unsigned nl_depth_10, const nl_read_span_type_6 nl_local_23, nl_type_12 *const nl_local_24, const size_t nl_local_25);

static void nl_fn_11(void)
{
    const uint8_t nl_element_3 = 40;
    const uint8_t nl_element_4 = 49;
    const uint8_t nl_element_5 = 43;
    const uint8_t nl_element_6 = 50;
    const uint8_t nl_element_7 = 41;
    const uint8_t nl_element_8 = 43;
    const uint8_t nl_element_9 = 51;
    const nl_type_11 nl_array_2 = { .elements = { nl_element_3, nl_element_4, nl_element_5, nl_element_6, nl_element_7, nl_element_8, nl_element_9, } };
    const nl_type_11 nl_local_1 = nl_array_2;
    (void)nl_local_1;
    const size_t nl_member_14 = ((size_t)UINTMAX_C(0));
    const _Bool nl_member_16 = ((_Bool)0);
    const nl_type_12 nl_product_12 = { .f0 = nl_member_14, .f1 = nl_member_16, };
    nl_type_12 nl_local_2 = nl_product_12;
    (void)nl_local_2;
    uint32_t nl_loan_result_19;
    {
        const nl_type_11 *const nl_local_3 = &nl_local_1;
        (void)nl_local_3;
        uint32_t nl_loan_result_21;
        {
            nl_type_12 *const nl_local_4 = &nl_local_2;
            (void)nl_local_4;
            const nl_type_11 *const nl_actual_25_0 = nl_local_3;
            const nl_read_span_type_6 nl_span_25 = { nl_actual_25_0->elements, 7 };
            (void)nl_span_25;
            const nl_read_span_type_6 nl_actual_23_0 = nl_span_25;
            nl_type_12 *const nl_actual_23_1 = nl_local_4;
            const size_t nl_actual_23_2 = ((size_t)UINTMAX_C(10));
            const uint32_t nl_call_23 = nl_fn_10(nl_depth_10 + 1, nl_actual_23_0, nl_actual_23_1, nl_actual_23_2);
            nl_loan_result_21 = nl_call_23;
        }
        nl_loan_result_19 = nl_loan_result_21;
    }
    const uint32_t nl_local_8 = nl_loan_result_19;
    (void)nl_local_8;
    const uint32_t nl_int_32_0 = nl_local_8;
    const uint32_t nl_int_32_1 = ((uint32_t)UINTMAX_C(6));
    const _Bool nl_binary_32 = (_Bool)((uintmax_t)nl_int_32_0 == (uintmax_t)nl_int_32_1);
    if (!(nl_binary_32)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const _Bool nl_binary_36 = !nl_local_2.f1;
    if (!(nl_binary_36)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    return;
}

static uint32_t nl_fn_10(const unsigned nl_depth_10, const nl_read_span_type_6 nl_local_12, nl_type_12 *const nl_local_13, const size_t nl_local_14)
{
    (void)nl_local_12;
    (void)nl_local_13;
    (void)nl_local_14;
    if (nl_depth_10 > NEWLANG_RECURSION_LIMIT)
        nl_recursion_limit();
    const nl_read_span_type_6 nl_actual_2_0 = nl_local_12;
    nl_type_12 *const nl_actual_2_1 = nl_local_13;
    const size_t nl_actual_2_2 = nl_local_14;
    const uint32_t nl_call_2 = nl_fn_12(nl_depth_10 + 1, nl_actual_2_0, nl_actual_2_1, nl_actual_2_2);
    const uint32_t nl_local_18 = nl_call_2;
    (void)nl_local_18;
    size_t *const nl_field_ref_9 = &(nl_local_13->f0);
    const size_t nl_read_10 = *nl_field_ref_9;
    const size_t nl_local_19 = nl_read_10;
    (void)nl_local_19;
    const size_t nl_int_16_0 = nl_local_19;
    const nl_read_span_type_6 nl_actual_15_0 = nl_local_12;
    const size_t nl_span_length_15 = nl_actual_15_0.length;
    const size_t nl_int_16_1 = nl_span_length_15;
    const _Bool nl_binary_16 = (_Bool)((uintmax_t)nl_int_16_0 < (uintmax_t)nl_int_16_1);
    uint32_t nl_if_value_1_17;
    if (nl_binary_16) {
        const nl_read_span_type_6 nl_actual_4_0 = nl_local_12;
        const size_t nl_actual_4_1 = nl_local_19;
        const uint8_t *const nl_span_4 = nl_actual_4_0.data + nl_actual_4_1;
        (void)nl_span_4;
        const uint8_t nl_read_5 = *nl_span_4;
        const uint8_t nl_int_7_0 = nl_read_5;
        const uint8_t nl_int_7_1 = 43;
        const _Bool nl_binary_7 = (_Bool)((uintmax_t)nl_int_7_0 == (uintmax_t)nl_int_7_1);
        uint32_t nl_if_value_2_8;
        if (nl_binary_7) {
            size_t *const nl_field_ref_4 = &(nl_local_13->f0);
            const size_t nl_int_7_0 = nl_local_19;
            const size_t nl_int_7_1 = ((size_t)UINTMAX_C(1));
            const size_t nl_binary_7 = (size_t)((uintmax_t)nl_int_7_0 + (uintmax_t)nl_int_7_1);
            const size_t nl_incoming_2 = nl_binary_7;
            *nl_field_ref_4 = nl_incoming_2;
            const nl_read_span_type_6 nl_actual_9_0 = nl_local_12;
            nl_type_12 *const nl_actual_9_1 = nl_local_13;
            const size_t nl_actual_9_2 = nl_local_14;
            const uint32_t nl_call_9 = nl_fn_10(nl_depth_10 + 1, nl_actual_9_0, nl_actual_9_1, nl_actual_9_2);
            const uint32_t nl_local_23 = nl_call_9;
            (void)nl_local_23;
            const uint32_t nl_int_17_0 = nl_local_18;
            const uint32_t nl_int_17_1 = ((uint32_t)UINTMAX_C(10000));
            const _Bool nl_binary_17 = (_Bool)((uintmax_t)nl_int_17_0 < (uintmax_t)nl_int_17_1);
            uint32_t nl_if_value_3_18;
            if (nl_binary_17) {
                const uint32_t nl_int_4_0 = nl_local_23;
                const uint32_t nl_int_4_1 = ((uint32_t)UINTMAX_C(10000));
                const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 < (uintmax_t)nl_int_4_1);
                uint32_t nl_if_value_4_5;
                if (nl_binary_4) {
                    const uint32_t nl_int_4_0 = nl_local_18;
                    const uint32_t nl_int_4_1 = nl_local_23;
                    const uint32_t nl_binary_4 = (uint32_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
                    nl_if_value_4_5 = nl_binary_4;
                } else {
                    nl_if_value_4_5 = ((uint32_t)UINTMAX_C(0));
                }
                nl_if_value_3_18 = nl_if_value_4_5;
            } else {
                nl_if_value_3_18 = ((uint32_t)UINTMAX_C(0));
            }
            nl_if_value_2_8 = nl_if_value_3_18;
        } else {
            nl_if_value_2_8 = nl_local_18;
        }
        nl_if_value_1_17 = nl_if_value_2_8;
    } else {
        nl_if_value_1_17 = nl_local_18;
    }
    return nl_if_value_1_17;
}

static uint32_t nl_fn_12(const unsigned nl_depth_10, const nl_read_span_type_6 nl_local_23, nl_type_12 *const nl_local_24, const size_t nl_local_25)
{
    (void)nl_local_23;
    (void)nl_local_24;
    (void)nl_local_25;
    if (nl_depth_10 > NEWLANG_RECURSION_LIMIT)
        nl_recursion_limit();
    size_t *const nl_field_ref_3 = &(nl_local_24->f0);
    const size_t nl_read_4 = *nl_field_ref_3;
    const size_t nl_local_26 = nl_read_4;
    (void)nl_local_26;
    const size_t nl_int_10_0 = nl_local_26;
    const nl_read_span_type_6 nl_actual_9_0 = nl_local_23;
    const size_t nl_span_length_9 = nl_actual_9_0.length;
    const size_t nl_int_10_1 = nl_span_length_9;
    const _Bool nl_binary_10 = (_Bool)((uintmax_t)nl_int_10_0 < (uintmax_t)nl_int_10_1);
    uint32_t nl_if_value_1_11;
    if (nl_binary_10) {
        const nl_read_span_type_6 nl_actual_4_0 = nl_local_23;
        const size_t nl_actual_4_1 = nl_local_26;
        const uint8_t *const nl_span_4 = nl_actual_4_0.data + nl_actual_4_1;
        (void)nl_span_4;
        const uint8_t nl_read_5 = *nl_span_4;
        const uint8_t nl_local_27 = nl_read_5;
        (void)nl_local_27;
        size_t *const nl_field_ref_10 = &(nl_local_24->f0);
        const size_t nl_int_13_0 = nl_local_26;
        const size_t nl_int_13_1 = ((size_t)UINTMAX_C(1));
        const size_t nl_binary_13 = (size_t)((uintmax_t)nl_int_13_0 + (uintmax_t)nl_int_13_1);
        const size_t nl_incoming_8 = nl_binary_13;
        *nl_field_ref_10 = nl_incoming_8;
        const uint8_t nl_int_17_0 = nl_local_27;
        const uint8_t nl_int_17_1 = 40;
        const _Bool nl_binary_17 = (_Bool)((uintmax_t)nl_int_17_0 == (uintmax_t)nl_int_17_1);
        uint32_t nl_if_value_2_18;
        if (nl_binary_17) {
            const _Bool nl_binary_4 = nl_local_25 == ((size_t)UINTMAX_C(0));
            if (nl_binary_4) {
                _Bool *const nl_field_ref_4 = &(nl_local_24->f1);
                const _Bool nl_incoming_2 = ((_Bool)1);
                *nl_field_ref_4 = nl_incoming_2;
                return ((uint32_t)UINTMAX_C(0));
            } else {
            }
            const nl_read_span_type_6 nl_actual_9_0 = nl_local_23;
            nl_type_12 *const nl_actual_9_1 = nl_local_24;
            const size_t nl_int_14_0 = nl_local_25;
            const size_t nl_int_14_1 = ((size_t)UINTMAX_C(1));
            const size_t nl_binary_14 = (size_t)((uintmax_t)nl_int_14_0 - (uintmax_t)nl_int_14_1);
            const size_t nl_actual_9_2 = nl_binary_14;
            const uint32_t nl_call_9 = nl_fn_10(nl_depth_10 + 1, nl_actual_9_0, nl_actual_9_1, nl_actual_9_2);
            const uint32_t nl_local_31 = nl_call_9;
            (void)nl_local_31;
            size_t *const nl_field_ref_18 = &(nl_local_24->f0);
            const size_t nl_read_19 = *nl_field_ref_18;
            const size_t nl_local_32 = nl_read_19;
            (void)nl_local_32;
            const size_t nl_int_25_0 = nl_local_32;
            const nl_read_span_type_6 nl_actual_24_0 = nl_local_23;
            const size_t nl_span_length_24 = nl_actual_24_0.length;
            const size_t nl_int_25_1 = nl_span_length_24;
            const _Bool nl_binary_25 = (_Bool)((uintmax_t)nl_int_25_0 < (uintmax_t)nl_int_25_1);
            if (nl_binary_25) {
                size_t *const nl_field_ref_4 = &(nl_local_24->f0);
                const size_t nl_int_7_0 = nl_local_32;
                const size_t nl_int_7_1 = ((size_t)UINTMAX_C(1));
                const size_t nl_binary_7 = (size_t)((uintmax_t)nl_int_7_0 + (uintmax_t)nl_int_7_1);
                const size_t nl_incoming_2 = nl_binary_7;
                *nl_field_ref_4 = nl_incoming_2;
            } else {
                _Bool *const nl_field_ref_4 = &(nl_local_24->f1);
                const _Bool nl_incoming_2 = ((_Bool)1);
                *nl_field_ref_4 = nl_incoming_2;
            }
            nl_if_value_2_18 = nl_local_31;
        } else {
            const uint8_t nl_int_4_0 = nl_local_27;
            const uint8_t nl_int_4_1 = 48;
            const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 >= (uintmax_t)nl_int_4_1);
            uint32_t nl_if_value_3_5;
            if (nl_binary_4) {
                const uint8_t nl_int_4_0 = nl_local_27;
                const uint8_t nl_int_4_1 = 48;
                const uint8_t nl_binary_4 = (uint8_t)((uintmax_t)nl_int_4_0 - (uintmax_t)nl_int_4_1);
                nl_if_value_3_5 = (uint32_t)nl_binary_4;
            } else {
                _Bool *const nl_field_ref_4 = &(nl_local_24->f1);
                const _Bool nl_incoming_2 = ((_Bool)1);
                *nl_field_ref_4 = nl_incoming_2;
                nl_if_value_3_5 = ((uint32_t)UINTMAX_C(0));
            }
            nl_if_value_2_18 = nl_if_value_3_5;
        }
        nl_if_value_1_11 = nl_if_value_2_18;
    } else {
        _Bool *const nl_field_ref_4 = &(nl_local_24->f1);
        const _Bool nl_incoming_2 = ((_Bool)1);
        *nl_field_ref_4 = nl_incoming_2;
        nl_if_value_1_11 = ((uint32_t)UINTMAX_C(0));
    }
    return nl_if_value_1_11;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
