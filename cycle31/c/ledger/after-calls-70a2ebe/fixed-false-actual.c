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
typedef struct { uint8_t elements[1]; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 1 && _Alignof(nl_type_11) == 1, "NewLang Array target layout");
typedef struct { size_t elements[3]; } nl_type_12;
_Static_assert(sizeof(nl_type_12) == 24 && _Alignof(nl_type_12) == 8, "NewLang Array target layout");
typedef struct { const uint8_t *data; size_t length; } nl_read_span_type_6;
typedef struct { uint8_t *data; size_t length; } nl_write_span_type_6;
typedef struct { const size_t *data; size_t length; } nl_read_span_type_7;
typedef struct { size_t *data; size_t length; } nl_write_span_type_7;
static void nl_fn_24(_Bool *const nl_local_11, _Bool *const nl_local_12);
static uint8_t nl_fn_25(const _Bool nl_local_4, const size_t nl_local_5, const nl_read_span_type_6 nl_local_6);
static void nl_fn_17(void);

static void nl_fn_24(_Bool *const nl_local_11, _Bool *const nl_local_12)
{
    (void)nl_local_11;
    (void)nl_local_12;
    const _Bool nl_read_7 = *nl_local_12;
    const _Bool nl_incoming_4 = nl_read_7;
    const _Bool nl_replace_old_4 = *nl_local_11;
    *nl_local_11 = nl_incoming_4;
    const _Bool nl_incoming_2 = nl_replace_old_4;
    *nl_local_12 = nl_incoming_2;
    return;
}

static uint8_t nl_fn_25(const _Bool nl_local_4, const size_t nl_local_5, const nl_read_span_type_6 nl_local_6)
{
    (void)nl_local_4;
    (void)nl_local_5;
    (void)nl_local_6;
    const size_t nl_int_5_0 = nl_local_5;
    const nl_read_span_type_6 nl_actual_4_0 = nl_local_6;
    const size_t nl_span_length_4 = nl_actual_4_0.length;
    const size_t nl_int_5_1 = nl_span_length_4;
    const _Bool nl_binary_5 = (_Bool)((uintmax_t)nl_int_5_0 < (uintmax_t)nl_int_5_1);
    _Bool nl_local_7 = nl_binary_5;
    (void)nl_local_7;
    _Bool nl_local_8 = ((_Bool)0);
    (void)nl_local_8;
    {
        _Bool *const nl_local_9 = &nl_local_7;
        (void)nl_local_9;
        {
            _Bool *const nl_local_10 = &nl_local_8;
            (void)nl_local_10;
            _Bool *const nl_actual_15_0 = nl_local_9;
            _Bool *const nl_actual_15_1 = nl_local_10;
            nl_fn_24(nl_actual_15_0, nl_actual_15_1);
        }
    }
    uint8_t nl_if_value_1_20;
    if (nl_local_7) {
        const nl_read_span_type_6 nl_actual_4_0 = nl_local_6;
        const size_t nl_actual_4_1 = nl_local_5;
        const uint8_t *const nl_span_4 = nl_actual_4_0.data + nl_actual_4_1;
        (void)nl_span_4;
        const uint8_t nl_read_5 = *nl_span_4;
        nl_if_value_1_20 = nl_read_5;
    } else {
        nl_if_value_1_20 = 0;
    }
    return nl_if_value_1_20;
}

static void nl_fn_17(void)
{
    const uint8_t nl_element_3 = 9;
    const nl_type_11 nl_array_2 = { .elements = { nl_element_3, } };
    const nl_type_11 nl_local_1 = nl_array_2;
    (void)nl_local_1;
    {
        const nl_type_11 *const nl_local_2 = &nl_local_1;
        (void)nl_local_2;
        const nl_type_11 *const nl_actual_9_0 = nl_local_2;
        const nl_read_span_type_6 nl_span_9 = { nl_actual_9_0->elements, 1 };
        (void)nl_span_9;
        const nl_read_span_type_6 nl_local_3 = nl_span_9;
        (void)nl_local_3;
        const _Bool nl_actual_12_0 = ((_Bool)1);
        const size_t nl_actual_12_1 = ((size_t)UINTMAX_C(0));
        const nl_read_span_type_6 nl_actual_12_2 = nl_local_3;
        const uint8_t nl_call_12 = nl_fn_25(nl_actual_12_0, nl_actual_12_1, nl_actual_12_2);
        const uint8_t nl_local_13 = nl_call_12;
        (void)nl_local_13;
        const _Bool nl_actual_18_0 = ((_Bool)1);
        const size_t nl_actual_18_1 = ((size_t)UINTMAX_C(99));
        const nl_read_span_type_6 nl_actual_18_2 = nl_local_3;
        const uint8_t nl_call_18 = nl_fn_25(nl_actual_18_0, nl_actual_18_1, nl_actual_18_2);
        const uint8_t nl_local_23 = nl_call_18;
        (void)nl_local_23;
        const uint8_t nl_int_26_0 = nl_local_13;
        const uint8_t nl_int_26_1 = 0;
        const _Bool nl_binary_26 = (_Bool)((uintmax_t)nl_int_26_0 == (uintmax_t)nl_int_26_1);
        _Bool nl_if_value_2_27;
        if (nl_binary_26) {
            const uint8_t nl_int_4_0 = nl_local_23;
            const uint8_t nl_int_4_1 = 0;
            const _Bool nl_binary_4 = (_Bool)((uintmax_t)nl_int_4_0 == (uintmax_t)nl_int_4_1);
            nl_if_value_2_27 = nl_binary_4;
        } else {
            nl_if_value_2_27 = 0;
        }
        if (!(nl_if_value_2_27)) {
            fputs("NewLang: assertion failed\n", stderr);
            abort();
        }
    }
    return;
}

int main(void)
{
    nl_fn_17();
    return 0;
}
