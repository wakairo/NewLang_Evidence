#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

_Static_assert(sizeof(size_t) == 8, "NewLang usize target size");
_Static_assert(_Alignof(size_t) == 8, "NewLang usize target alignment");

#include <stddef.h>
typedef struct { uint8_t elements[3]; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 3 && _Alignof(nl_type_10) == 1, "NewLang Array target layout");
typedef struct { const uint8_t *data; size_t length; } nl_read_span_type_10;
typedef struct { uint8_t *data; size_t length; } nl_write_span_type_10;
static void nl_fn_10(void);

static void nl_fn_10(void)
{
    const uint8_t nl_element_3 = 5;
    const uint8_t nl_element_4 = 7;
    const uint8_t nl_element_5 = 11;
    const nl_type_10 nl_array_2 = { .elements = { nl_element_3, nl_element_4, nl_element_5, } };
    const nl_type_10 nl_local_1 = nl_array_2;
    (void)nl_local_1;
    uint8_t nl_loan_result_8;
    {
        const nl_type_10 *const nl_local_2 = &nl_local_1;
        (void)nl_local_2;
        const nl_type_10 *const nl_actual_11_0 = nl_local_2;
        const nl_read_span_type_10 nl_span_11 = { nl_actual_11_0->elements, 3 };
        (void)nl_span_11;
        const nl_read_span_type_10 nl_actual_13_0 = nl_span_11;
        const size_t nl_actual_13_1 = ((size_t)UINTMAX_C(1));
        const uint8_t *const nl_span_13 = nl_actual_13_0.data + nl_actual_13_1;
        (void)nl_span_13;
        const uint8_t nl_read_14 = *nl_span_13;
        nl_loan_result_8 = nl_read_14;
    }
    const uint8_t nl_local_3 = nl_loan_result_8;
    (void)nl_local_3;
    (void)nl_local_3;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
