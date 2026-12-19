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
typedef struct { uint8_t tag; union { size_t variant_2; }; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 16 && _Alignof(nl_type_10) == 8 && offsetof(nl_type_10, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_10, variant_2) == 8 && sizeof(size_t) == 8 && _Alignof(size_t) == 8, "NewLang payload target layout");
typedef struct { uint8_t tag; union { uint8_t some; }; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 2 && _Alignof(nl_type_11) == 1 && offsetof(nl_type_11, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_11, some) == 1 && sizeof(uint8_t) == 1 && _Alignof(uint8_t) == 1, "NewLang payload target layout");
typedef struct { uint8_t elements[2]; } nl_type_12;
_Static_assert(sizeof(nl_type_12) == 2 && _Alignof(nl_type_12) == 1, "NewLang Array target layout");
typedef struct { const uint8_t *data; size_t length; } nl_read_span_type_12;
typedef struct { uint8_t *data; size_t length; } nl_write_span_type_12;
static nl_type_10 nl_fn_11(const size_t nl_local_3);
static void nl_fn_10(void);

static nl_type_10 nl_fn_11(const size_t nl_local_3)
{
    (void)nl_local_3;
    nl_type_10 nl_result_3 = {.tag = 2, .variant_2 = nl_local_3};
    return nl_result_3;
}

static void nl_fn_10(void)
{
    const uint8_t nl_element_3 = 11;
    const uint8_t nl_element_4 = 13;
    const nl_type_12 nl_array_2 = { .elements = { nl_element_3, nl_element_4, } };
    const nl_type_12 nl_local_1 = nl_array_2;
    (void)nl_local_1;
    nl_type_11 nl_result_8 = {.tag = 2, .some = 22};
    const nl_type_11 nl_local_2 = nl_result_8;
    (void)nl_local_2;
    const size_t nl_actual_11_0 = ((size_t)UINTMAX_C(715));
    const nl_type_10 nl_call_11 = nl_fn_11(nl_actual_11_0);
    const nl_type_10 nl_local_4 = nl_call_11;
    (void)nl_local_4;
    size_t nl_loan_result_15;
    {
        const nl_type_11 *const nl_local_5 = &nl_local_2;
        (void)nl_local_5;
        size_t nl_loan_result_17;
        {
            const nl_type_12 *const nl_local_6 = &nl_local_1;
            (void)nl_local_6;
            const nl_type_12 *const nl_actual_20_0 = nl_local_6;
            const nl_read_span_type_12 nl_span_20 = { nl_actual_20_0->elements, 2 };
            (void)nl_span_20;
            const nl_read_span_type_12 nl_actual_22_0 = nl_span_20;
            const size_t nl_actual_22_1 = ((size_t)UINTMAX_C(0));
            const uint8_t *const nl_span_22 = nl_actual_22_0.data + nl_actual_22_1;
            (void)nl_span_22;
            const uint8_t nl_read_23 = *nl_span_22;
            const uint8_t nl_local_7 = nl_read_23;
            (void)nl_local_7;
            const uint8_t nl_int_28_0 = nl_local_7;
            const uint8_t nl_int_28_1 = 11;
            const _Bool nl_binary_28 = (_Bool)((uintmax_t)nl_int_28_0 == (uintmax_t)nl_int_28_1);
            if (!(nl_binary_28)) {
                fputs("NewLang: assertion failed\n", stderr);
                abort();
            }
            const nl_type_11 *const nl_matched_3_32 = nl_local_5;
            size_t nl_match_value_3_32;
            switch (nl_matched_3_32->tag) {
            case 1: {
                nl_match_value_3_32 = ((size_t)UINTMAX_C(0));
                break;
            }
            case 2: {
                const uint8_t *const nl_local_8 = &nl_matched_3_32->some;
                (void)nl_local_8;
                const uint8_t nl_read_3 = *nl_local_8;
                const uint8_t nl_local_9 = nl_read_3;
                (void)nl_local_9;
                const uint8_t nl_int_8_0 = nl_local_9;
                const uint8_t nl_int_8_1 = 22;
                const _Bool nl_binary_8 = (_Bool)((uintmax_t)nl_int_8_0 == (uintmax_t)nl_int_8_1);
                if (!(nl_binary_8)) {
                    fputs("NewLang: assertion failed\n", stderr);
                    abort();
                }
                const nl_type_10 nl_matched_4_12 = nl_local_4;
                size_t nl_match_value_4_12;
                switch (nl_matched_4_12.tag) {
                case 1: {
                    nl_match_value_4_12 = ((size_t)UINTMAX_C(42));
                    break;
                }
                case 2: {
                    const size_t nl_local_10 = nl_matched_4_12.variant_2;
                    (void)nl_local_10;
                    nl_match_value_4_12 = nl_local_10;
                    break;
                }
                default: abort();
                }
                nl_match_value_3_32 = nl_match_value_4_12;
                break;
            }
            default: abort();
            }
            nl_loan_result_17 = nl_match_value_3_32;
        }
        nl_loan_result_15 = nl_loan_result_17;
    }
    const size_t nl_local_10 = nl_loan_result_15;
    (void)nl_local_10;
    const _Bool nl_binary_49 = nl_local_10 == ((size_t)UINTMAX_C(715));
    if (!(nl_binary_49)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
