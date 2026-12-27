/* Generated from l.nl. Change that file, not this one.
 * newlangc 0.1.0 (P0 bootstrap), sources sha256:39bc640539f7bfb450c4691e335833a00da0634efc72413cc2112f58c5d0bd0f
 * --emit-c-library --contracts=check */
#include "lib.h"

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
typedef struct { size_t f0; size_t f1; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 16 && _Alignof(nl_type_11) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_11, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_11, f1) == 8, "NewLang nominal field layout");
typedef struct { const uint8_t *data; size_t length; } nl_read_span_type_6;
typedef struct { uint8_t *data; size_t length; } nl_write_span_type_6;

/* A call of C can write a range only if no other argument passes a part of it. */
static inline __attribute__((unused)) void
nl_extern_apart(const char *function, const char *arguments,
                const void *a, size_t a_size, const void *b, size_t b_size)
{
    const uintptr_t a_start = (uintptr_t)a, b_start = (uintptr_t)b;
    if (a_size && b_size && a_start < b_start + b_size && b_start < a_start + a_size) {
        fprintf(stderr, "NewLang: %s: %s: the ranges overlap\n", function,
                arguments);
        abort();
    }
}
/* The address of an empty range. */
static __attribute__((unused)) _Alignas(max_align_t) unsigned char nl_extern_empty[1];
#ifndef NEWLANG_RECURSION_LIMIT
#define NEWLANG_RECURSION_LIMIT 1000
#endif
static _Noreturn void nl_recursion_limit(void)
{
    fputs("NewLang: recursion limit reached; NEWLANG_RECURSION_LIMIT sets it\n", stderr);
    abort();
}
enum { nl_depth_10 = 0 };
enum { nl_depth_13 = 0 };
uint32_t nl_extern_lib_note(uint32_t nl_a0);
static uint32_t nl_fn_12(const nl_read_span_type_6 nl_local_3, const nl_write_span_type_6 nl_local_4);
static uint32_t nl_fn_11(const uint32_t nl_local_14);
static uint32_t nl_fn_10(const unsigned nl_depth_10, const uint32_t nl_local_11);
static uint32_t nl_fn_13(const unsigned nl_depth_13, const nl_read_span_type_6 nl_local_19, nl_type_11 *const nl_local_20, const nl_write_span_type_6 nl_local_21);

static uint32_t nl_fn_12(const nl_read_span_type_6 nl_local_3, const nl_write_span_type_6 nl_local_4)
{
    (void)nl_local_3;
    (void)nl_local_4;
    const size_t nl_member_4 = ((size_t)UINTMAX_C(0));
    const size_t nl_member_6 = ((size_t)UINTMAX_C(0));
    const nl_type_11 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, };
    nl_type_11 nl_local_5 = nl_product_2;
    (void)nl_local_5;
    uint32_t nl_loan_result_9;
    {
        nl_type_11 *const nl_local_6 = &nl_local_5;
        (void)nl_local_6;
        const nl_read_span_type_6 nl_actual_11_0 = nl_local_3;
        nl_type_11 *const nl_actual_11_1 = nl_local_6;
        const nl_write_span_type_6 nl_actual_11_2 = nl_local_4;
        const uint32_t nl_call_11 = nl_fn_13(nl_depth_13 + 1, nl_actual_11_0, nl_actual_11_1, nl_actual_11_2);
        nl_loan_result_9 = nl_call_11;
    }
    return nl_loan_result_9;
}

static uint32_t nl_fn_11(const uint32_t nl_local_14)
{
    (void)nl_local_14;
    return nl_extern_lib_note(nl_local_14);
}

static uint32_t nl_fn_10(const unsigned nl_depth_10, const uint32_t nl_local_11)
{
    (void)nl_local_11;
    if (nl_depth_10 > NEWLANG_RECURSION_LIMIT)
        nl_recursion_limit();
    const uint32_t nl_int_4_0 = nl_local_11;
    const uint32_t nl_int_4_1 = ((uint32_t)UINTMAX_C(0));
    const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 == (uintmax_t)nl_int_4_1);
    if (nl_binary_4) {
        return ((uint32_t)UINTMAX_C(1));
    } else {
    }
    const uint32_t nl_int_12_0 = nl_local_11;
    const uint32_t nl_int_12_1 = ((uint32_t)UINTMAX_C(1));
    const uint32_t nl_binary_12 = (uint32_t)((uintmax_t)nl_int_12_0 - (uintmax_t)nl_int_12_1);
    const uint32_t nl_actual_9_0 = nl_binary_12;
    const uint32_t nl_call_9 = nl_fn_10(nl_depth_10 + 1, nl_actual_9_0);
    const uint32_t nl_local_13 = nl_call_9;
    (void)nl_local_13;
    const uint32_t nl_actual_15_0 = nl_local_13;
    const uint32_t nl_call_15 = nl_fn_11(nl_actual_15_0);
    const uint32_t nl_local_15 = nl_call_15;
    (void)nl_local_15;
    return nl_local_15;
}

static uint32_t nl_fn_13(const unsigned nl_depth_13, const nl_read_span_type_6 nl_local_19, nl_type_11 *const nl_local_20, const nl_write_span_type_6 nl_local_21)
{
    (void)nl_local_19;
    (void)nl_local_20;
    (void)nl_local_21;
    if (nl_depth_13 > NEWLANG_RECURSION_LIMIT)
        nl_recursion_limit();
    size_t *const nl_field_ref_3 = &(nl_local_20->f0);
    const size_t nl_read_4 = *nl_field_ref_3;
    const size_t nl_local_22 = nl_read_4;
    (void)nl_local_22;
    const size_t nl_int_10_0 = nl_local_22;
    const nl_read_span_type_6 nl_actual_9_0 = nl_local_19;
    const size_t nl_span_length_9 = nl_actual_9_0.length;
    const size_t nl_int_10_1 = nl_span_length_9;
    const _Bool nl_binary_10 = (_Bool)((uintmax_t)nl_int_10_0 < (uintmax_t)nl_int_10_1);
    uint32_t nl_if_value_1_11;
    if (nl_binary_10) {
        size_t *const nl_field_ref_4 = &(nl_local_20->f0);
        const size_t nl_int_7_0 = nl_local_22;
        const size_t nl_int_7_1 = ((size_t)UINTMAX_C(1));
        const size_t nl_binary_7 = (size_t)((uintmax_t)nl_int_7_0 + (uintmax_t)nl_int_7_1);
        const size_t nl_incoming_2 = nl_binary_7;
        *nl_field_ref_4 = nl_incoming_2;
        const size_t nl_int_12_0 = nl_local_22;
        const nl_write_span_type_6 nl_actual_11_0 = nl_local_21;
        const size_t nl_span_length_11 = nl_actual_11_0.length;
        const size_t nl_int_12_1 = nl_span_length_11;
        const _Bool nl_binary_12 = (_Bool)((uintmax_t)nl_int_12_0 < (uintmax_t)nl_int_12_1);
        if (nl_binary_12) {
            const nl_write_span_type_6 nl_actual_5_0 = nl_local_21;
            const size_t nl_actual_5_1 = nl_local_22;
            uint8_t *const nl_span_5 = nl_actual_5_0.data + nl_actual_5_1;
            (void)nl_span_5;
            const nl_read_span_type_6 nl_actual_8_0 = nl_local_19;
            const size_t nl_actual_8_1 = nl_local_22;
            const uint8_t *const nl_span_8 = nl_actual_8_0.data + nl_actual_8_1;
            (void)nl_span_8;
            const uint8_t nl_read_9 = *nl_span_8;
            const uint8_t nl_incoming_2 = nl_read_9;
            *nl_span_5 = nl_incoming_2;
        } else {
        }
        const size_t nl_binary_18 = nl_local_22 % ((size_t)UINTMAX_C(7));
        const uint32_t nl_actual_15_0 = (uint32_t)nl_binary_18;
        const uint32_t nl_call_15 = nl_fn_11(nl_actual_15_0);
        (void)nl_call_15;
        const nl_read_span_type_6 nl_actual_21_0 = nl_local_19;
        nl_type_11 *const nl_actual_21_1 = nl_local_20;
        const nl_write_span_type_6 nl_actual_21_2 = nl_local_21;
        const uint32_t nl_call_21 = nl_fn_13(nl_depth_13 + 1, nl_actual_21_0, nl_actual_21_1, nl_actual_21_2);
        nl_if_value_1_11 = nl_call_21;
    } else {
        nl_if_value_1_11 = ((uint32_t)UINTMAX_C(5));
    }
    return nl_if_value_1_11;
}

#include <stdio.h>
#include <stdlib.h>

static _Noreturn void nl_refuse(const char *function, const char *argument,
                                const char *reason)
{
    fprintf(stderr, "NewLang: %s: %s: %s\n", function, argument, reason);
    abort();
}
static inline uintptr_t nl_range_end(const char *function, const char *argument,
                                     const void *start, size_t count, size_t size,
                                     size_t alignment)
{
    const uintptr_t first = (uintptr_t)start;
    if (count > PTRDIFF_MAX / size)
        nl_refuse(function, argument, "2: the range is larger than PTRDIFF_MAX bytes");
    if (count * size > UINTPTR_MAX - first)
        nl_refuse(function, argument, "3: the range passes the last address");
    if (count && first % alignment)
        nl_refuse(function, argument, "5: the address does not suit the type");
    return first + count * size;
}

uint32_t run(const uint8_t *nl_a0, size_t nl_n0, uint8_t *nl_a1, size_t nl_n1)
{
    if (!nl_a0)
        nl_refuse("run", "s", "1: the pointer is NULL");
    if (!nl_a1)
        nl_refuse("run", "out", "1: the pointer is NULL");
    (void)nl_range_end("run", "s", nl_a0, nl_n0, sizeof(uint8_t), _Alignof(uint8_t));
    (void)nl_range_end("run", "out", nl_a1, nl_n1, sizeof(uint8_t), _Alignof(uint8_t));
    return nl_fn_12((nl_read_span_type_6){nl_a0, nl_n0}, (nl_write_span_type_6){nl_a1, nl_n1});
}

uint32_t again(uint32_t nl_a0)
{
    return nl_fn_10(1, nl_a0);
}
