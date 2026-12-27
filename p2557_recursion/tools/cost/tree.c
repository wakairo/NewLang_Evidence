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
typedef struct { size_t f0; size_t f1; uint64_t f2; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 24 && _Alignof(nl_type_11) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_11, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_11, f1) == 8, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_11, f2) == 16, "NewLang nominal field layout");
typedef struct { uint8_t tag; union { nl_heap_array some; }; } nl_type_13;
_Static_assert(sizeof(nl_type_13) == 24 && _Alignof(nl_type_13) == 8 && offsetof(nl_type_13, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_13, some) == 8 && sizeof(nl_heap_array) == 16 && _Alignof(nl_heap_array) == 8, "NewLang payload target layout");
typedef struct { const nl_type_11 *data; size_t length; } nl_read_span_type_11;
typedef struct { nl_type_11 *data; size_t length; } nl_write_span_type_11;
#ifndef NEWLANG_RECURSION_LIMIT
#define NEWLANG_RECURSION_LIMIT 1000
#endif
static _Noreturn void nl_recursion_limit(void)
{
    fputs("NewLang: recursion limit reached\n", stderr);
    abort();
}
enum { nl_depth_13 = 0 };
static void nl_fn_10(const nl_write_span_type_11 nl_local_3);
static void nl_fn_12(const nl_read_span_type_11 nl_local_5, const size_t nl_local_6);
static void nl_fn_11(void);
static uint64_t nl_fn_13(const unsigned nl_depth_13, const nl_read_span_type_11 nl_local_3, const size_t nl_local_4);

static void nl_fn_10(const nl_write_span_type_11 nl_local_3)
{
    (void)nl_local_3;
    size_t nl_loop_carry_3 = ((size_t)UINTMAX_C(0));
    for (;;) {
        const size_t nl_local_4 = nl_loop_carry_3;
        (void)nl_local_4;
        const size_t nl_int_5_0 = nl_local_4;
        const nl_write_span_type_11 nl_actual_4_0 = nl_local_3;
        const size_t nl_span_length_4 = nl_actual_4_0.length;
        const size_t nl_int_5_1 = nl_span_length_4;
        const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 < (uintmax_t)nl_int_5_1);
        if (nl_binary_5) {
            const _Bool nl_binary_4 = nl_local_4 < ((size_t)UINTMAX_C(100000000));
            if (nl_binary_4) {
                const nl_write_span_type_11 nl_actual_5_0 = nl_local_3;
                const size_t nl_actual_5_1 = nl_local_4;
                nl_type_11 *const nl_span_5 = nl_actual_5_0.data + nl_actual_5_1;
                (void)nl_span_5;
                const size_t nl_int_9_0 = nl_local_4;
                const size_t nl_int_9_1 = ((size_t)UINTMAX_C(2));
                const size_t nl_binary_9 = (size_t)((uintmax_t)nl_int_9_0 * (uintmax_t)nl_int_9_1);
                const size_t nl_int_11_0 = nl_binary_9;
                const size_t nl_int_11_1 = ((size_t)UINTMAX_C(1));
                const size_t nl_binary_11 = (size_t)((uintmax_t)nl_int_11_0 + (uintmax_t)nl_int_11_1);
                const size_t nl_member_12 = nl_binary_11;
                const size_t nl_int_15_0 = nl_local_4;
                const size_t nl_int_15_1 = ((size_t)UINTMAX_C(2));
                const size_t nl_binary_15 = (size_t)((uintmax_t)nl_int_15_0 * (uintmax_t)nl_int_15_1);
                const size_t nl_int_17_0 = nl_binary_15;
                const size_t nl_int_17_1 = ((size_t)UINTMAX_C(2));
                const size_t nl_binary_17 = (size_t)((uintmax_t)nl_int_17_0 + (uintmax_t)nl_int_17_1);
                const size_t nl_member_18 = nl_binary_17;
                const uint64_t nl_member_20 = ((uint64_t)UINTMAX_C(1));
                const nl_type_11 nl_product_6 = { .f0 = nl_member_12, .f1 = nl_member_18, .f2 = nl_member_20, };
                const nl_type_11 nl_incoming_2 = nl_product_6;
                *nl_span_5 = nl_incoming_2;
            } else {
            }
            const size_t nl_int_9_0 = nl_local_4;
            const size_t nl_int_9_1 = ((size_t)UINTMAX_C(1));
            const size_t nl_binary_9 = (size_t)((uintmax_t)nl_int_9_0 + (uintmax_t)nl_int_9_1);
            const size_t nl_loop_next_10_0 = nl_binary_9;
            nl_loop_carry_3 = nl_loop_next_10_0;
            continue;
        } else {
            return;
        }
    }
}

static void nl_fn_12(const nl_read_span_type_11 nl_local_5, const size_t nl_local_6)
{
    (void)nl_local_5;
    (void)nl_local_6;
    size_t nl_loop_carry_3 = ((size_t)UINTMAX_C(0));
    for (;;) {
        const size_t nl_local_7 = nl_loop_carry_3;
        (void)nl_local_7;
        const _Bool nl_binary_4 = nl_local_7 < nl_local_6;
        if (nl_binary_4) {
            const nl_read_span_type_11 nl_actual_2_0 = nl_local_5;
            const size_t nl_actual_2_1 = ((size_t)UINTMAX_C(0));
            const uint64_t nl_call_2 = nl_fn_13(nl_depth_13 + 1, nl_actual_2_0, nl_actual_2_1);
            const uint64_t nl_local_10 = nl_call_2;
            (void)nl_local_10;
            const uint64_t nl_int_9_0 = nl_local_10;
            const uint64_t nl_int_9_1 = ((uint64_t)UINTMAX_C(16383));
            const _Bool nl_binary_9 = (_Bool)((uintmax_t)nl_int_9_0 == (uintmax_t)nl_int_9_1);
            if (!(nl_binary_9)) {
                fputs("NewLang: assertion failed\n", stderr);
                abort();
            }
            const size_t nl_int_14_0 = nl_local_7;
            const size_t nl_int_14_1 = ((size_t)UINTMAX_C(1));
            const size_t nl_binary_14 = (size_t)((uintmax_t)nl_int_14_0 + (uintmax_t)nl_int_14_1);
            const size_t nl_loop_next_15_0 = nl_binary_14;
            nl_loop_carry_3 = nl_loop_next_15_0;
            continue;
        } else {
            return;
        }
    }
}

static void nl_fn_11(void)
{
    nl_type_13 nl_result_3 = {.tag = 1};
    if (nl_try_heap_array(&nl_result_3.some, ((size_t)UINTMAX_C(16383)), sizeof(nl_type_11)))
        nl_result_3.tag = 2;
    const nl_type_13 nl_matched_1_4 = nl_result_3;
    switch (nl_matched_1_4.tag) {
    case 1: {
        break;
    }
    case 2: {
        nl_heap_array nl_local_1 = nl_matched_1_4.some;
        (void)nl_local_1;
        {
            nl_heap_array *const nl_local_2 = &nl_local_1;
            (void)nl_local_2;
            nl_heap_array *const nl_actual_6_0 = nl_local_2;
            const nl_write_span_type_11 nl_span_6 = { (nl_type_11 *)nl_actual_6_0->data, nl_actual_6_0->length };
            (void)nl_span_6;
            const nl_write_span_type_11 nl_actual_4_0 = nl_span_6;
            nl_fn_10(nl_actual_4_0);
        }
        {
            const nl_heap_array *const nl_local_4 = &nl_local_1;
            (void)nl_local_4;
            const nl_heap_array *const nl_actual_12_0 = nl_local_4;
            const nl_read_span_type_11 nl_span_12 = { (nl_type_11 *)nl_actual_12_0->data, nl_actual_12_0->length };
            (void)nl_span_12;
            const nl_read_span_type_11 nl_actual_10_0 = nl_span_12;
            const size_t nl_actual_10_1 = ((size_t)UINTMAX_C(5000));
            nl_fn_12(nl_actual_10_0, nl_actual_10_1);
        }
        nl_release_heap(nl_local_1);
        break;
    }
    default: abort();
    }
    return;
}

static uint64_t nl_fn_13(const unsigned nl_depth_13, const nl_read_span_type_11 nl_local_3, const size_t nl_local_4)
{
    (void)nl_local_3;
    (void)nl_local_4;
    if (nl_depth_13 > NEWLANG_RECURSION_LIMIT)
        nl_recursion_limit();
    const size_t nl_int_5_0 = nl_local_4;
    const nl_read_span_type_11 nl_actual_4_0 = nl_local_3;
    const size_t nl_span_length_4 = nl_actual_4_0.length;
    const size_t nl_int_5_1 = nl_span_length_4;
    const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 < (uintmax_t)nl_int_5_1);
    uint64_t nl_if_value_1_6;
    if (nl_binary_5) {
        const nl_read_span_type_11 nl_actual_4_0 = nl_local_3;
        const size_t nl_actual_4_1 = nl_local_4;
        const nl_type_11 *const nl_span_4 = nl_actual_4_0.data + nl_actual_4_1;
        (void)nl_span_4;
        const nl_type_11 *const nl_local_5 = nl_span_4;
        (void)nl_local_5;
        const nl_read_span_type_11 nl_actual_7_0 = nl_local_3;
        const size_t *const nl_field_ref_10 = &(nl_local_5->f0);
        const size_t nl_read_11 = *nl_field_ref_10;
        const size_t nl_actual_7_1 = nl_read_11;
        const uint64_t nl_call_7 = nl_fn_13(nl_depth_13 + 1, nl_actual_7_0, nl_actual_7_1);
        const uint64_t nl_local_8 = nl_call_7;
        (void)nl_local_8;
        const nl_read_span_type_11 nl_actual_14_0 = nl_local_3;
        const size_t *const nl_field_ref_17 = &(nl_local_5->f1);
        const size_t nl_read_18 = *nl_field_ref_17;
        const size_t nl_actual_14_1 = nl_read_18;
        const uint64_t nl_call_14 = nl_fn_13(nl_depth_13 + 1, nl_actual_14_0, nl_actual_14_1);
        const uint64_t nl_local_11 = nl_call_14;
        (void)nl_local_11;
        const uint64_t nl_int_23_0 = nl_local_8;
        const uint64_t nl_int_23_1 = nl_local_11;
        const uint64_t nl_binary_23 = (uint64_t)((uintmax_t)nl_int_23_0 + (uintmax_t)nl_int_23_1);
        const uint64_t nl_int_27_0 = nl_binary_23;
        const uint64_t *const nl_field_ref_25 = &(nl_local_5->f2);
        const uint64_t nl_read_26 = *nl_field_ref_25;
        const uint64_t nl_int_27_1 = nl_read_26;
        const uint64_t nl_binary_27 = (uint64_t)((uintmax_t)nl_int_27_0 + (uintmax_t)nl_int_27_1);
        nl_if_value_1_6 = nl_binary_27;
    } else {
        nl_if_value_1_6 = ((uint64_t)UINTMAX_C(0));
    }
    return nl_if_value_1_6;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
