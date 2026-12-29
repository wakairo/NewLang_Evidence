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
typedef struct { uint8_t tag; union { nl_heap_array variant_2; }; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 24 && _Alignof(nl_type_10) == 8 && offsetof(nl_type_10, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_10, variant_2) == 8 && sizeof(nl_heap_array) == 16 && _Alignof(nl_heap_array) == 8, "NewLang payload target layout");
typedef struct { uint8_t tag; union { nl_heap_array some; }; } nl_type_12;
_Static_assert(sizeof(nl_type_12) == 24 && _Alignof(nl_type_12) == 8 && offsetof(nl_type_12, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_12, some) == 8 && sizeof(nl_heap_array) == 16 && _Alignof(nl_heap_array) == 8, "NewLang payload target layout");
typedef struct { const uint8_t *data; size_t length; } nl_read_span_type_5;
typedef struct { uint8_t *data; size_t length; } nl_write_span_type_5;
static nl_type_10 nl_fn_10(const nl_heap_array nl_local_4, const _Bool nl_local_5);
static nl_type_10 nl_fn_14(const nl_type_10 nl_local_6);
static void nl_fn_13(const nl_type_10 nl_local_8, const size_t nl_local_9);
static void nl_fn_11(const size_t nl_local_1);
static void nl_fn_12(void);

static nl_type_10 nl_fn_10(const nl_heap_array nl_local_4, const _Bool nl_local_5)
{
    (void)nl_local_4;
    (void)nl_local_5;
    nl_type_10 nl_if_value_1_3;
    if (nl_local_5) {
        nl_release_heap(nl_local_4);
        nl_type_10 nl_result_5 = {.tag = 1};
        nl_if_value_1_3 = nl_result_5;
    } else {
        nl_type_10 nl_result_3 = {.tag = 2, .variant_2 = nl_local_4};
        nl_if_value_1_3 = nl_result_3;
    }
    return nl_if_value_1_3;
}

static nl_type_10 nl_fn_14(const nl_type_10 nl_local_6)
{
    (void)nl_local_6;
    return nl_local_6;
}

static void nl_fn_13(const nl_type_10 nl_local_8, const size_t nl_local_9)
{
    (void)nl_local_8;
    (void)nl_local_9;
    const nl_type_10 nl_matched_1_3 = nl_local_8;
    switch (nl_matched_1_3.tag) {
    case 1: {
        break;
    }
    case 2: {
        const nl_heap_array nl_local_10 = nl_matched_1_3.variant_2;
        (void)nl_local_10;
        size_t nl_loan_result_2;
        {
            const nl_heap_array *const nl_local_11 = &nl_local_10;
            (void)nl_local_11;
            const nl_heap_array *const nl_actual_5_0 = nl_local_11;
            const nl_read_span_type_5 nl_span_5 = { (uint8_t *)nl_actual_5_0->data, nl_actual_5_0->length };
            (void)nl_span_5;
            const nl_read_span_type_5 nl_actual_6_0 = nl_span_5;
            const size_t nl_span_length_6 = nl_actual_6_0.length;
            nl_loan_result_2 = nl_span_length_6;
        }
        const size_t nl_local_12 = nl_loan_result_2;
        (void)nl_local_12;
        const _Bool nl_binary_11 = nl_local_12 == nl_local_9;
        if (!(nl_binary_11)) {
            fputs("NewLang: assertion failed\n", stderr);
            abort();
        }
        nl_release_heap(nl_local_10);
        break;
    }
    default: abort();
    }
    return;
}

static void nl_fn_11(const size_t nl_local_1)
{
    (void)nl_local_1;
    nl_type_12 nl_result_3 = {.tag = 1};
    if (nl_try_heap_array(&nl_result_3.some, ((size_t)UINTMAX_C(3)), sizeof(uint8_t)))
        nl_result_3.tag = 2;
    const nl_type_12 nl_matched_1_4 = nl_result_3;
    switch (nl_matched_1_4.tag) {
    case 1: {
        break;
    }
    case 2: {
        const nl_heap_array nl_local_2 = nl_matched_1_4.some;
        (void)nl_local_2;
        nl_type_12 nl_result_3 = {.tag = 1};
        if (nl_try_heap_array(&nl_result_3.some, nl_local_1, sizeof(uint8_t)))
            nl_result_3.tag = 2;
        const nl_type_12 nl_matched_2_4 = nl_result_3;
        switch (nl_matched_2_4.tag) {
        case 1: {
            nl_release_heap(nl_local_2);
            break;
        }
        case 2: {
            const nl_heap_array nl_local_3 = nl_matched_2_4.some;
            (void)nl_local_3;
            const nl_heap_array nl_actual_5_0 = nl_local_3;
            const _Bool nl_actual_5_1 = ((_Bool)0);
            const nl_type_10 nl_call_5 = nl_fn_10(nl_actual_5_0, nl_actual_5_1);
            const nl_type_10 nl_actual_4_0 = nl_call_5;
            const nl_type_10 nl_call_4 = nl_fn_14(nl_actual_4_0);
            const nl_type_10 nl_actual_3_0 = nl_call_4;
            const nl_type_10 nl_call_3 = nl_fn_14(nl_actual_3_0);
            const nl_type_10 nl_actual_2_0 = nl_call_3;
            const size_t nl_actual_2_1 = nl_local_1;
            nl_fn_13(nl_actual_2_0, nl_actual_2_1);
            size_t nl_loan_result_10;
            {
                const nl_heap_array *const nl_local_10 = &nl_local_2;
                (void)nl_local_10;
                const nl_heap_array *const nl_actual_13_0 = nl_local_10;
                const nl_read_span_type_5 nl_span_13 = { (uint8_t *)nl_actual_13_0->data, nl_actual_13_0->length };
                (void)nl_span_13;
                const nl_read_span_type_5 nl_actual_14_0 = nl_span_13;
                const size_t nl_span_length_14 = nl_actual_14_0.length;
                nl_loan_result_10 = nl_span_length_14;
            }
            const size_t nl_local_11 = nl_loan_result_10;
            (void)nl_local_11;
            const _Bool nl_binary_19 = nl_local_11 == ((size_t)UINTMAX_C(3));
            if (!(nl_binary_19)) {
                fputs("NewLang: assertion failed\n", stderr);
                abort();
            }
            const nl_heap_array nl_actual_25_0 = nl_local_2;
            const _Bool nl_actual_25_1 = ((_Bool)1);
            const nl_type_10 nl_call_25 = nl_fn_10(nl_actual_25_0, nl_actual_25_1);
            const nl_type_10 nl_actual_24_0 = nl_call_25;
            const nl_type_10 nl_call_24 = nl_fn_14(nl_actual_24_0);
            const nl_type_10 nl_actual_23_0 = nl_call_24;
            const nl_type_10 nl_call_23 = nl_fn_14(nl_actual_23_0);
            const nl_type_10 nl_actual_22_0 = nl_call_23;
            const size_t nl_actual_22_1 = ((size_t)UINTMAX_C(3));
            nl_fn_13(nl_actual_22_0, nl_actual_22_1);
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

static void nl_fn_12(void)
{
    const size_t nl_actual_2_0 = ((size_t)UINTMAX_C(3));
    nl_fn_11(nl_actual_2_0);
    const size_t nl_actual_5_0 = ((size_t)UINTMAX_C(5));
    nl_fn_11(nl_actual_5_0);
    return;
}

int main(void)
{
    nl_fn_12();
    return 0;
}
