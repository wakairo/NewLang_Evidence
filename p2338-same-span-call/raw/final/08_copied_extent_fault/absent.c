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
static nl_type_10 nl_fn_10(const nl_type_10 nl_local_2, const size_t nl_local_3);
static void nl_fn_11(void);

static nl_type_10 nl_fn_10(const nl_type_10 nl_local_2, const size_t nl_local_3)
{
    (void)nl_local_2;
    (void)nl_local_3;
    nl_type_10 nl_local_4 = nl_local_2;
    (void)nl_local_4;
    {
        nl_type_10 *const nl_local_5 = &nl_local_4;
        (void)nl_local_5;
        nl_type_10 *const nl_actual_8_0 = nl_local_5;
        const nl_write_span_type_10 nl_span_8 = { nl_actual_8_0->elements, 3 };
        (void)nl_span_8;
        const nl_write_span_type_10 nl_actual_11_0 = nl_span_8;
        const size_t nl_actual_11_1 = ((size_t)UINTMAX_C(1));
        const size_t nl_actual_11_2 = ((size_t)UINTMAX_C(2));
        const nl_write_span_type_10 nl_span_11 = { nl_actual_11_2 ? nl_actual_11_0.data + nl_actual_11_1 : NULL, nl_actual_11_2 };
        (void)nl_span_11;
        const nl_write_span_type_10 nl_local_6 = nl_span_11;
        (void)nl_local_6;
        const size_t nl_local_7 = ((size_t)UINTMAX_C(1));
        (void)nl_local_7;
        const size_t nl_local_8 = nl_local_7;
        (void)nl_local_8;
        const nl_write_span_type_10 nl_actual_23_0 = nl_local_6;
        const size_t nl_actual_23_1 = ((size_t)UINTMAX_C(0));
        const size_t nl_actual_23_2 = nl_local_8;
        const nl_write_span_type_10 nl_span_23 = { nl_actual_23_2 ? nl_actual_23_0.data + nl_actual_23_1 : NULL, nl_actual_23_2 };
        (void)nl_span_23;
        const nl_write_span_type_10 nl_local_9 = nl_span_23;
        (void)nl_local_9;
        const size_t nl_int_29_0 = nl_local_3;
        const nl_write_span_type_10 nl_actual_28_0 = nl_local_9;
        const size_t nl_span_length_28 = nl_actual_28_0.length;
        const size_t nl_int_29_1 = nl_span_length_28;
        const _Bool nl_binary_29 = (_Bool)((uintmax_t)nl_int_29_0 < (uintmax_t)nl_int_29_1);
        _Bool nl_if_value_2_30;
        if (nl_binary_29) {
            const _Bool nl_binary_4 = nl_local_3 < ((size_t)UINTMAX_C(2));
            nl_if_value_2_30 = nl_binary_4;
        } else {
            nl_if_value_2_30 = 0;
        }
        if (nl_if_value_2_30) {
            const nl_write_span_type_10 nl_actual_5_0 = nl_local_6;
            const size_t nl_actual_5_1 = nl_local_3;
            uint8_t *const nl_span_5 = nl_actual_5_0.data + nl_actual_5_1;
            (void)nl_span_5;
            const uint8_t nl_incoming_2 = 71;
            const uint8_t nl_replace_old_2 = *nl_span_5;
            *nl_span_5 = nl_incoming_2;
            (void)nl_replace_old_2;
        } else {
        }
    }
    return nl_local_4;
}

static void nl_fn_11(void)
{
    const uint8_t nl_element_3 = 29;
    const uint8_t nl_element_4 = 57;
    const uint8_t nl_element_5 = 83;
    const nl_type_10 nl_array_2 = { .elements = { nl_element_3, nl_element_4, nl_element_5, } };
    const nl_type_10 nl_local_1 = nl_array_2;
    (void)nl_local_1;
    const nl_type_10 nl_actual_8_0 = nl_local_1;
    const size_t nl_actual_8_1 = ((size_t)UINTMAX_C(1));
    const nl_type_10 nl_call_8 = nl_fn_10(nl_actual_8_0, nl_actual_8_1);
    const nl_type_10 nl_local_10 = nl_call_8;
    (void)nl_local_10;
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
