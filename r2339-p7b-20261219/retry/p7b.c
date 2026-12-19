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

_Static_assert(UINT16_MAX == 65535 && sizeof(uint16_t) == 2 && _Alignof(uint16_t) == 2, "NewLang requires the checked u16 target layout");
#include <stddef.h>
typedef struct { unsigned char empty; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 1 && _Alignof(nl_type_11) == 1, "NewLang Array target layout");
typedef struct { const uint16_t *data; size_t length; } nl_read_span_type_11;
typedef struct { uint16_t *data; size_t length; } nl_write_span_type_11;
static size_t nl_fn_10(const nl_type_11 nl_local_2);
static void nl_fn_11(void);

static size_t nl_fn_10(const nl_type_11 nl_local_2)
{
    (void)nl_local_2;
    size_t nl_loan_result_2;
    {
        const nl_type_11 *const nl_local_3 = &nl_local_2;
        (void)nl_local_3;
        const nl_type_11 *const nl_actual_5_0 = nl_local_3;
        (void)nl_actual_5_0;
        const nl_read_span_type_11 nl_span_5 = { NULL, 0 };
        (void)nl_span_5;
        const nl_read_span_type_11 nl_local_4 = nl_span_5;
        (void)nl_local_4;
        const nl_read_span_type_11 nl_actual_9_0 = nl_local_4;
        const size_t nl_span_length_9 = nl_actual_9_0.length;
        const size_t nl_local_5 = nl_span_length_9;
        (void)nl_local_5;
        const nl_read_span_type_11 nl_actual_15_0 = nl_local_4;
        const size_t nl_actual_15_1 = nl_local_5;
        const size_t nl_actual_15_2 = ((size_t)UINTMAX_C(0));
        const nl_read_span_type_11 nl_span_15 = { nl_actual_15_2 ? nl_actual_15_0.data + nl_actual_15_1 : NULL, nl_actual_15_2 };
        (void)nl_span_15;
        const nl_read_span_type_11 nl_local_6 = nl_span_15;
        (void)nl_local_6;
        const nl_read_span_type_11 nl_actual_19_0 = nl_local_6;
        const size_t nl_span_length_19 = nl_actual_19_0.length;
        nl_loan_result_2 = nl_span_length_19;
    }
    return nl_loan_result_2;
}

static void nl_fn_11(void)
{
    const nl_type_11 nl_array_2 = {0};
    const nl_type_11 nl_local_1 = nl_array_2;
    (void)nl_local_1;
    const nl_type_11 nl_actual_5_0 = nl_local_1;
    const size_t nl_call_5 = nl_fn_10(nl_actual_5_0);
    const size_t nl_local_7 = nl_call_5;
    (void)nl_local_7;
    const _Bool nl_binary_11 = nl_local_7 == ((size_t)UINTMAX_C(0));
    if (!(nl_binary_11)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
