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
typedef struct { uint8_t elements[4]; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 4 && _Alignof(nl_type_10) == 1, "NewLang Array target layout");
typedef struct { size_t elements[4]; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 32 && _Alignof(nl_type_11) == 8, "NewLang Array target layout");
typedef struct { const uint8_t *data; size_t length; } nl_read_span_type_6;
typedef struct { uint8_t *data; size_t length; } nl_write_span_type_6;
typedef struct { const size_t *data; size_t length; } nl_read_span_type_7;
typedef struct { size_t *data; size_t length; } nl_write_span_type_7;
static void nl_fn_12(const uint8_t nl_local_10);
static void nl_fn_10(size_t *const nl_local_7, size_t *const nl_local_8, const nl_type_10 *const nl_local_9);
static void nl_fn_11(void);

static void nl_fn_12(const uint8_t nl_local_10)
{
    (void)nl_local_10;
    return;
}

static void nl_fn_10(size_t *const nl_local_7, size_t *const nl_local_8, const nl_type_10 *const nl_local_9)
{
    (void)nl_local_7;
    (void)nl_local_8;
    (void)nl_local_9;
    const size_t nl_incoming_2 = ((size_t)UINTMAX_C(1));
    *nl_local_7 = nl_incoming_2;
    const size_t nl_incoming_6 = ((size_t)UINTMAX_C(99));
    *nl_local_8 = nl_incoming_6;
    const nl_type_10 *const nl_actual_12_0 = nl_local_9;
    const nl_read_span_type_6 nl_span_12 = { nl_actual_12_0->elements, 4 };
    (void)nl_span_12;
    const nl_read_span_type_6 nl_actual_15_0 = nl_span_12;
    const size_t nl_read_14 = *nl_local_7;
    const size_t nl_actual_15_1 = nl_read_14;
    const uint8_t *const nl_span_15 = nl_actual_15_0.data + nl_actual_15_1;
    (void)nl_span_15;
    const uint8_t nl_read_16 = *nl_span_15;
    const uint8_t nl_actual_10_0 = nl_read_16;
    nl_fn_12(nl_actual_10_0);
    return;
}

static void nl_fn_11(void)
{
    const size_t nl_element_3 = ((size_t)UINTMAX_C(0));
    const size_t nl_element_4 = ((size_t)UINTMAX_C(0));
    const size_t nl_element_5 = ((size_t)UINTMAX_C(0));
    const size_t nl_element_6 = ((size_t)UINTMAX_C(0));
    const nl_type_11 nl_array_2 = { .elements = { nl_element_3, nl_element_4, nl_element_5, nl_element_6, } };
    nl_type_11 nl_local_1 = nl_array_2;
    (void)nl_local_1;
    const size_t nl_element_10 = ((size_t)UINTMAX_C(0));
    const size_t nl_element_11 = ((size_t)UINTMAX_C(0));
    const size_t nl_element_12 = ((size_t)UINTMAX_C(0));
    const size_t nl_element_13 = ((size_t)UINTMAX_C(0));
    const nl_type_11 nl_array_9 = { .elements = { nl_element_10, nl_element_11, nl_element_12, nl_element_13, } };
    nl_type_11 nl_local_2 = nl_array_9;
    (void)nl_local_2;
    const uint8_t nl_element_17 = 1;
    const uint8_t nl_element_18 = 2;
    const uint8_t nl_element_19 = 3;
    const uint8_t nl_element_20 = 4;
    const nl_type_10 nl_array_16 = { .elements = { nl_element_17, nl_element_18, nl_element_19, nl_element_20, } };
    const nl_type_10 nl_local_3 = nl_array_16;
    (void)nl_local_3;
    {
        const nl_type_10 *const nl_local_4 = &nl_local_3;
        (void)nl_local_4;
        {
            nl_type_11 *const nl_local_5 = &nl_local_1;
            (void)nl_local_5;
            {
                nl_type_11 *const nl_local_6 = &nl_local_2;
                (void)nl_local_6;
                nl_type_11 *const nl_actual_31_0 = nl_local_5;
                const nl_write_span_type_7 nl_span_31 = { nl_actual_31_0->elements, 4 };
                (void)nl_span_31;
                const nl_write_span_type_7 nl_actual_33_0 = nl_span_31;
                const size_t nl_actual_33_1 = ((size_t)UINTMAX_C(0));
                size_t *const nl_span_33 = nl_actual_33_0.data + nl_actual_33_1;
                (void)nl_span_33;
                size_t *const nl_actual_29_0 = nl_span_33;
                nl_type_11 *const nl_actual_35_0 = nl_local_6;
                const nl_write_span_type_7 nl_span_35 = { nl_actual_35_0->elements, 4 };
                (void)nl_span_35;
                const nl_write_span_type_7 nl_actual_37_0 = nl_span_35;
                const size_t nl_actual_37_1 = ((size_t)UINTMAX_C(0));
                size_t *const nl_span_37 = nl_actual_37_0.data + nl_actual_37_1;
                (void)nl_span_37;
                size_t *const nl_actual_29_1 = nl_span_37;
                const nl_type_10 *const nl_actual_29_2 = nl_local_4;
                nl_fn_10(nl_actual_29_0, nl_actual_29_1, nl_actual_29_2);
            }
        }
    }
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
