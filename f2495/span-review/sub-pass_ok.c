#if defined(__GNUC__) && !defined(__clang__) && (__GNUC__ < 14 || (__GNUC__ == 14 && __GNUC_MINOR__ < 2))
#error "NewLang C17 requires GCC 14.2 or later, or Clang; older GCC can miscompile valid C (PR114207)"
#endif
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

_Static_assert(sizeof(size_t) == 8, "NewLang usize target size");
_Static_assert(_Alignof(size_t) == 8, "NewLang usize target alignment");

#include <stddef.h>
typedef struct { uint8_t elements[9]; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 9 && _Alignof(nl_type_10) == 1, "NewLang Array target layout");
typedef struct { uint8_t elements[3]; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 3 && _Alignof(nl_type_11) == 1, "NewLang Array target layout");
typedef struct { const uint8_t *data; size_t length; } nl_read_span_type_6;
typedef struct { uint8_t *data; size_t length; } nl_write_span_type_6;
static void nl_fn_12(const uint8_t nl_local_9);
static void nl_fn_10(const nl_read_span_type_6 nl_local_5, const nl_read_span_type_6 nl_local_6, const size_t nl_local_7);
static void nl_fn_11(void);

static void nl_fn_12(const uint8_t nl_local_9)
{
    (void)nl_local_9;
    return;
}

static void nl_fn_10(const nl_read_span_type_6 nl_local_5, const nl_read_span_type_6 nl_local_6, const size_t nl_local_7)
{
    (void)nl_local_5;
    (void)nl_local_6;
    (void)nl_local_7;
    const size_t nl_int_5_0 = ((size_t)UINTMAX_C(2));
    const nl_read_span_type_6 nl_actual_4_0 = nl_local_5;
    const size_t nl_span_length_4 = nl_actual_4_0.length;
    const size_t nl_int_5_1 = nl_span_length_4;
    const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 <= (uintmax_t)nl_int_5_1);
    if (nl_binary_5) {
        const nl_read_span_type_6 nl_actual_5_0 = nl_local_5;
        const size_t nl_actual_5_1 = ((size_t)UINTMAX_C(1));
        const size_t nl_actual_5_2 = ((size_t)UINTMAX_C(1));
        const nl_read_span_type_6 nl_span_5 = { nl_actual_5_2 ? nl_actual_5_0.data + nl_actual_5_1 : NULL, nl_actual_5_2 };
        (void)nl_span_5;
        const nl_read_span_type_6 nl_local_8 = nl_span_5;
        (void)nl_local_8;
        const size_t nl_int_11_0 = ((size_t)UINTMAX_C(0));
        const nl_read_span_type_6 nl_actual_10_0 = nl_local_8;
        const size_t nl_span_length_10 = nl_actual_10_0.length;
        const size_t nl_int_11_1 = nl_span_length_10;
        const _Bool nl_binary_11 = (_Bool)((uintmax_t)nl_int_11_0 < (uintmax_t)nl_int_11_1);
        if (nl_binary_11) {
            const nl_read_span_type_6 nl_actual_5_0 = nl_local_8;
            const size_t nl_actual_5_1 = ((size_t)UINTMAX_C(0));
            const uint8_t *const nl_span_5 = nl_actual_5_0.data + nl_actual_5_1;
            (void)nl_span_5;
            const uint8_t nl_read_6 = *nl_span_5;
            const uint8_t nl_actual_2_0 = nl_read_6;
            nl_fn_12(nl_actual_2_0);
        } else {
        }
    } else {
    }
    return;
}

static void nl_fn_11(void)
{
    const uint8_t nl_element_3 = 1;
    const uint8_t nl_element_4 = 2;
    const uint8_t nl_element_5 = 3;
    const nl_type_11 nl_array_2 = { .elements = { nl_element_3, nl_element_4, nl_element_5, } };
    const nl_type_11 nl_local_1 = nl_array_2;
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
    const nl_type_10 nl_array_8 = { .elements = { nl_element_9, nl_element_10, nl_element_11, nl_element_12, nl_element_13, nl_element_14, nl_element_15, nl_element_16, nl_element_17, } };
    const nl_type_10 nl_local_2 = nl_array_8;
    (void)nl_local_2;
    {
        const nl_type_11 *const nl_local_3 = &nl_local_1;
        (void)nl_local_3;
        {
            const nl_type_10 *const nl_local_4 = &nl_local_2;
            (void)nl_local_4;
            const nl_type_11 *const nl_actual_26_0 = nl_local_3;
            const nl_read_span_type_6 nl_span_26 = { nl_actual_26_0->elements, 3 };
            (void)nl_span_26;
            const nl_read_span_type_6 nl_actual_24_0 = nl_span_26;
            const nl_type_10 *const nl_actual_28_0 = nl_local_4;
            const nl_read_span_type_6 nl_span_28 = { nl_actual_28_0->elements, 9 };
            (void)nl_span_28;
            const nl_read_span_type_6 nl_actual_24_1 = nl_span_28;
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
