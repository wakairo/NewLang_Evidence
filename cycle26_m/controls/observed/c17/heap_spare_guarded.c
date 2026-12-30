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
_Static_assert(PTRDIFF_MAX == INTMAX_C(9223372036854775807), "NewLang range size mismatch");
typedef struct { void *data; size_t length; } nl_heap_array;
static void *(*volatile nl_allocate_zeroed)(size_t, size_t) = calloc;
static inline _Bool nl_try_heap_array(nl_heap_array *array, size_t length, size_t size)
{
    array->data = NULL;
    array->length = length;
    if (length - 1 < PTRDIFF_MAX / size)
        array->data = nl_allocate_zeroed(length, size);
    return !length || array->data;
}
static void (*volatile nl_release_zeroed)(void *) = free;
static inline void nl_release_heap(nl_heap_array array)
{
    if (array.length)
        nl_release_zeroed(array.data);
}
typedef struct { nl_heap_array f0; nl_heap_array f1; } nl_type_12;
_Static_assert(sizeof(nl_type_12) == 32 && _Alignof(nl_type_12) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_12, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_12, f1) == 16, "NewLang nominal field layout");
typedef struct { uint8_t tag; union { nl_heap_array some; }; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 24 && _Alignof(nl_type_11) == 8 && offsetof(nl_type_11, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_11, some) == 8 && sizeof(nl_heap_array) == 16 && _Alignof(nl_heap_array) == 8, "NewLang payload target layout");
typedef struct { const uint8_t *data; size_t length; } nl_read_span_type_6;
typedef struct { uint8_t *data; size_t length; } nl_write_span_type_6;
static _Bool nl_fn_11(nl_type_12 *const nl_local_7);
static void nl_fn_10(void);

static _Bool nl_fn_11(nl_type_12 *const nl_local_7)
{
    (void)nl_local_7;
    nl_type_11 nl_result_3 = {.tag = 1};
    if (nl_try_heap_array(&nl_result_3.some, ((size_t)UINTMAX_C(1)), sizeof(uint8_t)))
        nl_result_3.tag = 2;
    const nl_type_11 nl_matched_1_4 = nl_result_3;
    _Bool nl_match_value_1_4;
    switch (nl_matched_1_4.tag) {
    case 1: {
        nl_match_value_1_4 = ((_Bool)0);
        break;
    }
    case 2: {
        const nl_heap_array nl_local_8 = nl_matched_1_4.some;
        (void)nl_local_8;
        nl_heap_array *const nl_field_ref_4 = &(nl_local_7->f0);
        const nl_heap_array nl_incoming_2 = nl_local_8;
        const nl_heap_array nl_replace_old_2 = *nl_field_ref_4;
        *nl_field_ref_4 = nl_incoming_2;
        const nl_heap_array nl_local_9 = nl_replace_old_2;
        (void)nl_local_9;
        nl_heap_array *const nl_field_ref_10 = &(nl_local_7->f1);
        const nl_heap_array nl_incoming_8 = nl_local_9;
        const nl_heap_array nl_replace_old_8 = *nl_field_ref_10;
        *nl_field_ref_10 = nl_incoming_8;
        const nl_heap_array nl_local_10 = nl_replace_old_8;
        (void)nl_local_10;
        nl_heap_array *const nl_field_ref_16 = &(nl_local_7->f0);
        const nl_heap_array nl_incoming_14 = nl_local_10;
        const nl_heap_array nl_replace_old_14 = *nl_field_ref_16;
        *nl_field_ref_16 = nl_incoming_14;
        nl_release_heap(nl_replace_old_14);
        nl_match_value_1_4 = ((_Bool)1);
        break;
    }
    default: abort();
    }
    return nl_match_value_1_4;
}

static void nl_fn_10(void)
{
    nl_type_11 nl_result_3 = {.tag = 1};
    if (nl_try_heap_array(&nl_result_3.some, ((size_t)UINTMAX_C(4)), sizeof(uint8_t)))
        nl_result_3.tag = 2;
    const nl_type_11 nl_matched_1_4 = nl_result_3;
    switch (nl_matched_1_4.tag) {
    case 1: {
        break;
    }
    case 2: {
        const nl_heap_array nl_local_1 = nl_matched_1_4.some;
        (void)nl_local_1;
        nl_type_11 nl_result_3 = {.tag = 1};
        if (nl_try_heap_array(&nl_result_3.some, ((size_t)UINTMAX_C(6)), sizeof(uint8_t)))
            nl_result_3.tag = 2;
        const nl_type_11 nl_matched_2_4 = nl_result_3;
        switch (nl_matched_2_4.tag) {
        case 1: {
            nl_release_heap(nl_local_1);
            break;
        }
        case 2: {
            const nl_heap_array nl_local_2 = nl_matched_2_4.some;
            (void)nl_local_2;
            const nl_heap_array nl_member_4 = nl_local_1;
            const nl_heap_array nl_member_6 = nl_local_2;
            const nl_type_12 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, };
            nl_type_12 nl_local_3 = nl_product_2;
            (void)nl_local_3;
            _Bool nl_loop_value_11;
            uint8_t nl_loop_carry_11 = 0;
            _Bool nl_loop_carry_11_1 = ((_Bool)0);
            for (;;) {
                const uint8_t nl_local_4 = nl_loop_carry_11;
                (void)nl_local_4;
                const _Bool nl_local_5 = nl_loop_carry_11_1;
                (void)nl_local_5;
                const uint8_t nl_int_4_0 = nl_local_4;
                const uint8_t nl_int_4_1 = 3;
                const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 < (uintmax_t)nl_int_4_1);
                if (nl_binary_4) {
                    _Bool nl_loan_result_2;
                    {
                        nl_type_12 *const nl_local_6 = &nl_local_3;
                        (void)nl_local_6;
                        nl_type_12 *const nl_actual_4_0 = nl_local_6;
                        const _Bool nl_call_4 = nl_fn_11(nl_actual_4_0);
                        nl_loan_result_2 = nl_call_4;
                    }
                    const _Bool nl_local_8 = nl_loan_result_2;
                    (void)nl_local_8;
                    _Bool nl_if_value_5_9;
                    if (nl_local_8) {
                        const _Bool nl_binary_3 = !nl_local_5;
                        nl_if_value_5_9 = nl_binary_3;
                    } else {
                        nl_if_value_5_9 = nl_local_5;
                    }
                    const _Bool nl_local_9 = nl_if_value_5_9;
                    (void)nl_local_9;
                    const uint8_t nl_int_14_0 = nl_local_4;
                    const uint8_t nl_int_14_1 = 1;
                    const uint8_t nl_binary_14 = (uint8_t)((uintmax_t)nl_int_14_0 + (uintmax_t)nl_int_14_1);
                    const uint8_t nl_loop_next_16_0 = nl_binary_14;
                    const _Bool nl_loop_next_16_1 = nl_local_9;
                    nl_loop_carry_11 = nl_loop_next_16_0;
                    nl_loop_carry_11_1 = nl_loop_next_16_1;
                    continue;
                } else {
                    nl_loop_value_11 = nl_local_5;
                    break;
                }
            }
            const _Bool nl_local_4 = nl_loop_value_11;
            (void)nl_local_4;
            size_t nl_loan_result_14;
            {
                const nl_type_12 *const nl_local_5 = &nl_local_3;
                (void)nl_local_5;
                const nl_heap_array *const nl_field_ref_17 = &(nl_local_5->f0);
                const nl_heap_array *const nl_actual_18_0 = nl_field_ref_17;
                const nl_read_span_type_6 nl_span_18 = { (uint8_t *)nl_actual_18_0->data, nl_actual_18_0->length };
                (void)nl_span_18;
                const nl_read_span_type_6 nl_actual_19_0 = nl_span_18;
                const size_t nl_span_length_19 = nl_actual_19_0.length;
                nl_loan_result_14 = nl_span_length_19;
            }
            const size_t nl_local_6 = nl_loan_result_14;
            (void)nl_local_6;
            const nl_type_12 nl_pattern_23 = nl_local_3;
            const nl_heap_array nl_local_7 = nl_pattern_23.f0;
            (void)nl_local_7;
            const nl_heap_array nl_local_8 = nl_pattern_23.f1;
            (void)nl_local_8;
            nl_release_heap(nl_local_7);
            nl_release_heap(nl_local_8);
            size_t nl_if_value_3_33;
            if (nl_local_4) {
                nl_if_value_3_33 = ((size_t)UINTMAX_C(6));
            } else {
                nl_if_value_3_33 = ((size_t)UINTMAX_C(4));
            }
            const size_t nl_local_9 = nl_if_value_3_33;
            (void)nl_local_9;
            const _Bool nl_binary_38 = nl_local_6 == nl_local_9;
            if (!(nl_binary_38)) {
                fputs("NewLang: assertion failed\n", stderr);
                abort();
            }
            break;
        }
        default: abort();
        }
        break;
    }
    default: abort();
    }
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
