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
typedef struct { uint8_t elements[6]; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 6 && _Alignof(nl_type_10) == 1, "NewLang Array target layout");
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
enum { nl_depth_12 = 0 };
static void nl_fn_10(void);
static void nl_fn_13(const nl_write_span_type_6 nl_local_18, const size_t nl_local_19, const size_t nl_local_20);
static size_t nl_fn_11(const nl_write_span_type_6 nl_local_13);
static void nl_fn_12(const unsigned nl_depth_12, const nl_write_span_type_6 nl_local_11);

static void nl_fn_10(void)
{
    const uint8_t nl_element_3 = 5;
    const uint8_t nl_element_4 = 2;
    const uint8_t nl_element_5 = 9;
    const uint8_t nl_element_6 = 1;
    const uint8_t nl_element_7 = 5;
    const uint8_t nl_element_8 = 0;
    const nl_type_10 nl_array_2 = { .elements = { nl_element_3, nl_element_4, nl_element_5, nl_element_6, nl_element_7, nl_element_8, } };
    nl_type_10 nl_local_1 = nl_array_2;
    (void)nl_local_1;
    {
        nl_type_10 *const nl_local_2 = &nl_local_1;
        (void)nl_local_2;
        nl_type_10 *const nl_actual_15_0 = nl_local_2;
        const nl_write_span_type_6 nl_span_15 = { nl_actual_15_0->elements, 6 };
        (void)nl_span_15;
        const nl_write_span_type_6 nl_actual_13_0 = nl_span_15;
        nl_fn_12(nl_depth_12 + 1, nl_actual_13_0);
    }
    uint8_t nl_loan_result_17;
    {
        const nl_type_10 *const nl_local_4 = &nl_local_1;
        (void)nl_local_4;
        const nl_type_10 *const nl_actual_20_0 = nl_local_4;
        const nl_read_span_type_6 nl_span_20 = { nl_actual_20_0->elements, 6 };
        (void)nl_span_20;
        const nl_read_span_type_6 nl_actual_22_0 = nl_span_20;
        const size_t nl_actual_22_1 = ((size_t)UINTMAX_C(0));
        const uint8_t *const nl_span_22 = nl_actual_22_0.data + nl_actual_22_1;
        (void)nl_span_22;
        const uint8_t nl_read_23 = *nl_span_22;
        nl_loan_result_17 = nl_read_23;
    }
    const uint8_t nl_local_5 = nl_loan_result_17;
    (void)nl_local_5;
    const uint8_t nl_int_28_0 = nl_local_5;
    const uint8_t nl_int_28_1 = 0;
    const _Bool nl_binary_28 = (_Bool)((uintmax_t)nl_int_28_0 == (uintmax_t)nl_int_28_1);
    if (!(nl_binary_28)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    uint8_t nl_loan_result_31;
    {
        const nl_type_10 *const nl_local_6 = &nl_local_1;
        (void)nl_local_6;
        const nl_type_10 *const nl_actual_34_0 = nl_local_6;
        const nl_read_span_type_6 nl_span_34 = { nl_actual_34_0->elements, 6 };
        (void)nl_span_34;
        const nl_read_span_type_6 nl_actual_36_0 = nl_span_34;
        const size_t nl_actual_36_1 = ((size_t)UINTMAX_C(5));
        const uint8_t *const nl_span_36 = nl_actual_36_0.data + nl_actual_36_1;
        (void)nl_span_36;
        const uint8_t nl_read_37 = *nl_span_36;
        nl_loan_result_31 = nl_read_37;
    }
    const uint8_t nl_local_7 = nl_loan_result_31;
    (void)nl_local_7;
    const uint8_t nl_int_42_0 = nl_local_7;
    const uint8_t nl_int_42_1 = 9;
    const _Bool nl_binary_42 = (_Bool)((uintmax_t)nl_int_42_0 == (uintmax_t)nl_int_42_1);
    if (!(nl_binary_42)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    uint8_t nl_loan_result_45;
    {
        const nl_type_10 *const nl_local_8 = &nl_local_1;
        (void)nl_local_8;
        const nl_type_10 *const nl_actual_48_0 = nl_local_8;
        const nl_read_span_type_6 nl_span_48 = { nl_actual_48_0->elements, 6 };
        (void)nl_span_48;
        const nl_read_span_type_6 nl_actual_50_0 = nl_span_48;
        const size_t nl_actual_50_1 = ((size_t)UINTMAX_C(2));
        const uint8_t *const nl_span_50 = nl_actual_50_0.data + nl_actual_50_1;
        (void)nl_span_50;
        const uint8_t nl_read_51 = *nl_span_50;
        nl_loan_result_45 = nl_read_51;
    }
    const uint8_t nl_local_9 = nl_loan_result_45;
    (void)nl_local_9;
    const uint8_t nl_int_56_0 = nl_local_9;
    const uint8_t nl_int_56_1 = 2;
    const _Bool nl_binary_56 = (_Bool)((uintmax_t)nl_int_56_0 == (uintmax_t)nl_int_56_1);
    if (!(nl_binary_56)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    return;
}

static void nl_fn_13(const nl_write_span_type_6 nl_local_18, const size_t nl_local_19, const size_t nl_local_20)
{
    (void)nl_local_18;
    (void)nl_local_19;
    (void)nl_local_20;
    const size_t nl_int_5_0 = nl_local_19;
    const nl_write_span_type_6 nl_actual_4_0 = nl_local_18;
    const size_t nl_span_length_4 = nl_actual_4_0.length;
    const size_t nl_int_5_1 = nl_span_length_4;
    const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 < (uintmax_t)nl_int_5_1);
    if (nl_binary_5) {
        const size_t nl_int_5_0 = nl_local_20;
        const nl_write_span_type_6 nl_actual_4_0 = nl_local_18;
        const size_t nl_span_length_4 = nl_actual_4_0.length;
        const size_t nl_int_5_1 = nl_span_length_4;
        const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 < (uintmax_t)nl_int_5_1);
        if (nl_binary_5) {
            const nl_write_span_type_6 nl_actual_4_0 = nl_local_18;
            const size_t nl_actual_4_1 = nl_local_19;
            uint8_t *const nl_span_4 = nl_actual_4_0.data + nl_actual_4_1;
            (void)nl_span_4;
            const uint8_t nl_read_5 = *nl_span_4;
            const uint8_t nl_local_21 = nl_read_5;
            (void)nl_local_21;
            const nl_write_span_type_6 nl_actual_11_0 = nl_local_18;
            const size_t nl_actual_11_1 = nl_local_19;
            uint8_t *const nl_span_11 = nl_actual_11_0.data + nl_actual_11_1;
            (void)nl_span_11;
            const nl_write_span_type_6 nl_actual_14_0 = nl_local_18;
            const size_t nl_actual_14_1 = nl_local_20;
            uint8_t *const nl_span_14 = nl_actual_14_0.data + nl_actual_14_1;
            (void)nl_span_14;
            const uint8_t nl_read_15 = *nl_span_14;
            const uint8_t nl_incoming_8 = nl_read_15;
            *nl_span_11 = nl_incoming_8;
            const nl_write_span_type_6 nl_actual_20_0 = nl_local_18;
            const size_t nl_actual_20_1 = nl_local_20;
            uint8_t *const nl_span_20 = nl_actual_20_0.data + nl_actual_20_1;
            (void)nl_span_20;
            const uint8_t nl_incoming_17 = nl_local_21;
            *nl_span_20 = nl_incoming_17;
        } else {
        }
    } else {
    }
    return;
}

static size_t nl_fn_11(const nl_write_span_type_6 nl_local_13)
{
    (void)nl_local_13;
    const nl_write_span_type_6 nl_actual_3_0 = nl_local_13;
    const size_t nl_span_length_3 = nl_actual_3_0.length;
    const size_t nl_local_14 = nl_span_length_3;
    (void)nl_local_14;
    const _Bool nl_binary_8 = nl_local_14 == ((size_t)UINTMAX_C(0));
    if (nl_binary_8) {
        return ((size_t)UINTMAX_C(0));
    } else {
    }
    const nl_write_span_type_6 nl_actual_15_0 = nl_local_13;
    const size_t nl_actual_15_1 = ((size_t)UINTMAX_C(0));
    uint8_t *const nl_span_15 = nl_actual_15_0.data + nl_actual_15_1;
    (void)nl_span_15;
    const uint8_t nl_read_16 = *nl_span_15;
    const uint8_t nl_local_15 = nl_read_16;
    (void)nl_local_15;
    size_t nl_loop_carry_21 = ((size_t)UINTMAX_C(1));
    size_t nl_loop_carry_21_1 = ((size_t)UINTMAX_C(0));
    for (;;) {
        const size_t nl_local_16 = nl_loop_carry_21;
        (void)nl_local_16;
        const size_t nl_local_17 = nl_loop_carry_21_1;
        (void)nl_local_17;
        const _Bool nl_binary_4 = nl_local_16 < nl_local_14;
        if (nl_binary_4) {
            const nl_write_span_type_6 nl_actual_4_0 = nl_local_13;
            const size_t nl_actual_4_1 = nl_local_16;
            uint8_t *const nl_span_4 = nl_actual_4_0.data + nl_actual_4_1;
            (void)nl_span_4;
            const uint8_t nl_read_5 = *nl_span_4;
            const uint8_t nl_int_7_0 = nl_read_5;
            const uint8_t nl_int_7_1 = nl_local_15;
            const _Bool nl_binary_7 = (_Bool)((uintmax_t)nl_int_7_0 < (uintmax_t)nl_int_7_1);
            if (nl_binary_7) {
                const size_t nl_int_4_0 = nl_local_17;
                const size_t nl_int_4_1 = ((size_t)UINTMAX_C(1));
                const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
                const size_t nl_int_6_0 = nl_binary_4;
                const size_t nl_int_6_1 = nl_local_14;
                const _Bool nl_binary_6 = (_Bool)((uintmax_t)nl_int_6_0 < (uintmax_t)nl_int_6_1);
                if (nl_binary_6) {
                    const nl_write_span_type_6 nl_actual_2_0 = nl_local_13;
                    const size_t nl_actual_2_1 = nl_local_16;
                    const size_t nl_int_7_0 = nl_local_17;
                    const size_t nl_int_7_1 = ((size_t)UINTMAX_C(1));
                    const size_t nl_binary_7 = (size_t)((uintmax_t)nl_int_7_0 + (uintmax_t)nl_int_7_1);
                    const size_t nl_actual_2_2 = nl_binary_7;
                    nl_fn_13(nl_actual_2_0, nl_actual_2_1, nl_actual_2_2);
                    const size_t nl_int_11_0 = nl_local_16;
                    const size_t nl_int_11_1 = ((size_t)UINTMAX_C(1));
                    const size_t nl_binary_11 = (size_t)((uintmax_t)nl_int_11_0 + (uintmax_t)nl_int_11_1);
                    const size_t nl_loop_next_15_0 = nl_binary_11;
                    const size_t nl_int_14_0 = nl_local_17;
                    const size_t nl_int_14_1 = ((size_t)UINTMAX_C(1));
                    const size_t nl_binary_14 = (size_t)((uintmax_t)nl_int_14_0 + (uintmax_t)nl_int_14_1);
                    const size_t nl_loop_next_15_1 = nl_binary_14;
                    nl_loop_carry_21 = nl_loop_next_15_0;
                    nl_loop_carry_21_1 = nl_loop_next_15_1;
                    continue;
                } else {
                    const size_t nl_int_4_0 = nl_local_16;
                    const size_t nl_int_4_1 = ((size_t)UINTMAX_C(1));
                    const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
                    const size_t nl_loop_next_6_0 = nl_binary_4;
                    const size_t nl_loop_next_6_1 = nl_local_17;
                    nl_loop_carry_21 = nl_loop_next_6_0;
                    nl_loop_carry_21_1 = nl_loop_next_6_1;
                    continue;
                }
            } else {
                const size_t nl_int_4_0 = nl_local_16;
                const size_t nl_int_4_1 = ((size_t)UINTMAX_C(1));
                const size_t nl_binary_4 = (size_t)((uintmax_t)nl_int_4_0 + (uintmax_t)nl_int_4_1);
                const size_t nl_loop_next_6_0 = nl_binary_4;
                const size_t nl_loop_next_6_1 = nl_local_17;
                nl_loop_carry_21 = nl_loop_next_6_0;
                nl_loop_carry_21_1 = nl_loop_next_6_1;
                continue;
            }
        } else {
            const nl_write_span_type_6 nl_actual_2_0 = nl_local_13;
            const size_t nl_actual_2_1 = ((size_t)UINTMAX_C(0));
            const size_t nl_actual_2_2 = nl_local_17;
            nl_fn_13(nl_actual_2_0, nl_actual_2_1, nl_actual_2_2);
            return nl_local_17;
        }
    }
}

static void nl_fn_12(const unsigned nl_depth_12, const nl_write_span_type_6 nl_local_11)
{
    (void)nl_local_11;
    if (nl_depth_12 > NEWLANG_RECURSION_LIMIT)
        nl_recursion_limit();
    const nl_write_span_type_6 nl_actual_3_0 = nl_local_11;
    const size_t nl_span_length_3 = nl_actual_3_0.length;
    const size_t nl_local_12 = nl_span_length_3;
    (void)nl_local_12;
    const _Bool nl_binary_8 = nl_local_12 < ((size_t)UINTMAX_C(2));
    if (nl_binary_8) {
        return;
    } else {
    }
    const nl_write_span_type_6 nl_actual_13_0 = nl_local_11;
    const size_t nl_call_13 = nl_fn_11(nl_actual_13_0);
    const size_t nl_local_16 = nl_call_13;
    (void)nl_local_16;
    const _Bool nl_binary_19 = nl_local_16 < nl_local_12;
    if (nl_binary_19) {
        const nl_write_span_type_6 nl_actual_6_0 = nl_local_11;
        const size_t nl_actual_6_1 = ((size_t)UINTMAX_C(0));
        const size_t nl_actual_6_2 = nl_local_16;
        const nl_write_span_type_6 nl_span_6 = { nl_actual_6_2 ? nl_actual_6_0.data + nl_actual_6_1 : NULL, nl_actual_6_2 };
        (void)nl_span_6;
        const nl_write_span_type_6 nl_actual_2_0 = nl_span_6;
        nl_fn_12(nl_depth_12 + 1, nl_actual_2_0);
        const nl_write_span_type_6 nl_actual_18_0 = nl_local_11;
        const size_t nl_int_12_0 = nl_local_16;
        const size_t nl_int_12_1 = ((size_t)UINTMAX_C(1));
        const size_t nl_binary_12 = (size_t)((uintmax_t)nl_int_12_0 + (uintmax_t)nl_int_12_1);
        const size_t nl_actual_18_1 = nl_binary_12;
        const size_t nl_int_15_0 = nl_local_12;
        const size_t nl_int_15_1 = nl_local_16;
        const size_t nl_binary_15 = (size_t)((uintmax_t)nl_int_15_0 - (uintmax_t)nl_int_15_1);
        const size_t nl_int_17_0 = nl_binary_15;
        const size_t nl_int_17_1 = ((size_t)UINTMAX_C(1));
        const size_t nl_binary_17 = (size_t)((uintmax_t)nl_int_17_0 - (uintmax_t)nl_int_17_1);
        const size_t nl_actual_18_2 = nl_binary_17;
        const nl_write_span_type_6 nl_span_18 = { nl_actual_18_2 ? nl_actual_18_0.data + nl_actual_18_1 : NULL, nl_actual_18_2 };
        (void)nl_span_18;
        const nl_write_span_type_6 nl_actual_8_0 = nl_span_18;
        nl_fn_12(nl_depth_12 + 1, nl_actual_8_0);
    } else {
    }
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
