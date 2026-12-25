#if defined(__GNUC__) && !defined(__clang__) && (__GNUC__ < 14 || (__GNUC__ == 14 && __GNUC_MINOR__ < 2))
#error "NewLang C17 requires GCC 14.2 or later, or Clang; older GCC can miscompile valid C (PR114207)"
#endif
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdlib.h>
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

_Static_assert(sizeof(size_t) == 8, "NewLang usize target size");
_Static_assert(_Alignof(size_t) == 8, "NewLang usize target alignment");

#include <stddef.h>
typedef struct { uint8_t elements[9]; } nl_type_12;
_Static_assert(sizeof(nl_type_12) == 9 && _Alignof(nl_type_12) == 1, "NewLang Array target layout");
typedef struct { uint8_t elements[3]; } nl_type_13;
_Static_assert(sizeof(nl_type_13) == 3 && _Alignof(nl_type_13) == 1, "NewLang Array target layout");
typedef struct { const uint8_t *data; size_t length; } nl_read_span_type_6;
typedef struct { uint8_t *data; size_t length; } nl_write_span_type_6;
typedef struct { uint8_t tag; union { nl_read_span_type_6 some; }; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 24 && _Alignof(nl_type_11) == 8 && offsetof(nl_type_11, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_11, some) == 8 && sizeof(nl_read_span_type_6) == 16 && _Alignof(nl_read_span_type_6) == 8, "NewLang payload target layout");
static void nl_fn_12(const uint8_t nl_local_10);
static void nl_fn_10(const nl_type_11 nl_local_5, const nl_type_11 nl_local_6, const size_t nl_local_7);
static void nl_fn_11(void);

static void nl_fn_12(const uint8_t nl_local_10)
{
    (void)nl_local_10;
    return;
}

static void nl_fn_10(const nl_type_11 nl_local_5, const nl_type_11 nl_local_6, const size_t nl_local_7)
{
    (void)nl_local_5;
    (void)nl_local_6;
    (void)nl_local_7;
    const nl_type_11 nl_matched_1_3 = nl_local_5;
    switch (nl_matched_1_3.tag) {
    case 1: {
        break;
    }
    case 2: {
        const nl_read_span_type_6 nl_local_8 = nl_matched_1_3.some;
        (void)nl_local_8;
        const nl_type_11 nl_matched_2_3 = nl_local_6;
        switch (nl_matched_2_3.tag) {
        case 1: {
            break;
        }
        case 2: {
            const nl_read_span_type_6 nl_local_9 = nl_matched_2_3.some;
            (void)nl_local_9;
            const size_t nl_int_5_0 = nl_local_7;
            const nl_read_span_type_6 nl_actual_4_0 = nl_local_8;
            const size_t nl_span_length_4 = nl_actual_4_0.length;
            const size_t nl_int_5_1 = nl_span_length_4;
            const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 < (uintmax_t)nl_int_5_1);
            if (nl_binary_5) {
                const nl_read_span_type_6 nl_actual_5_0 = nl_local_8;
                const size_t nl_actual_5_1 = nl_local_7;
                const uint8_t *const nl_span_5 = nl_actual_5_0.data + nl_actual_5_1;
                (void)nl_span_5;
                const uint8_t nl_read_6 = *nl_span_5;
                const uint8_t nl_actual_2_0 = nl_read_6;
                nl_fn_12(nl_actual_2_0);
            } else {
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

static void nl_fn_11(void)
{
    const uint8_t nl_element_3 = 1;
    const uint8_t nl_element_4 = 2;
    const uint8_t nl_element_5 = 3;
    const nl_type_13 nl_array_2 = { .elements = { nl_element_3, nl_element_4, nl_element_5, } };
    const nl_type_13 nl_local_1 = nl_array_2;
    (void)nl_local_1;
    const uint8_t nl_element_9 = 1;
    const uint8_t nl_element_10 = 2;
    const uint8_t nl_element_11 = 3;
    const uint8_t nl_element_12 = 1;
    const uint8_t nl_element_13 = 2;
    const uint8_t nl_element_14 = 3;
    const uint8_t nl_element_15 = 1;
    const uint8_t nl_element_16 = 2;
    const uint8_t nl_element_17 = 3;
    const nl_type_12 nl_array_8 = { .elements = { nl_element_9, nl_element_10, nl_element_11, nl_element_12, nl_element_13, nl_element_14, nl_element_15, nl_element_16, nl_element_17, } };
    const nl_type_12 nl_local_2 = nl_array_8;
    (void)nl_local_2;
    {
        const nl_type_13 *const nl_local_3 = &nl_local_1;
        (void)nl_local_3;
        {
            const nl_type_12 *const nl_local_4 = &nl_local_2;
            (void)nl_local_4;
            const nl_type_13 *const nl_actual_26_0 = nl_local_3;
            const nl_read_span_type_6 nl_span_26 = { nl_actual_26_0->elements, 3 };
            (void)nl_span_26;
            nl_type_11 nl_result_27 = {.tag = 2, .some = nl_span_26};
            const nl_type_11 nl_actual_24_0 = nl_result_27;
            const nl_type_12 *const nl_actual_29_0 = nl_local_4;
            const nl_read_span_type_6 nl_span_29 = { nl_actual_29_0->elements, 9 };
            (void)nl_span_29;
            nl_type_11 nl_result_30 = {.tag = 2, .some = nl_span_29};
            const nl_type_11 nl_actual_24_1 = nl_result_30;
            const size_t nl_actual_24_2 = ((size_t)UINTMAX_C(5));
            nl_fn_10(nl_actual_24_0, nl_actual_24_1, nl_actual_24_2);
        }
    }
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
