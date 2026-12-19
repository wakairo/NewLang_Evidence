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
typedef struct { uint8_t elements[3]; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 3 && _Alignof(nl_type_10) == 1, "NewLang Array target layout");
typedef struct { const uint8_t *data; size_t length; } nl_read_span_type_10;
typedef struct { uint8_t *data; size_t length; } nl_write_span_type_10;
static size_t nl_fn_10(const size_t nl_local_16, const size_t nl_local_17);
static void nl_fn_11(void);

static size_t nl_fn_10(const size_t nl_local_16, const size_t nl_local_17)
{
    (void)nl_local_16;
    (void)nl_local_17;
    (void)nl_local_17;
    return nl_local_16;
}

static void nl_fn_11(void)
{
    const uint8_t nl_element_3 = 17;
    const uint8_t nl_element_4 = 53;
    const uint8_t nl_element_5 = 97;
    const nl_type_10 nl_array_2 = { .elements = { nl_element_3, nl_element_4, nl_element_5, } };
    const nl_type_10 nl_local_1 = nl_array_2;
    (void)nl_local_1;
    size_t nl_local_2 = ((size_t)UINTMAX_C(1));
    (void)nl_local_2;
    size_t nl_local_3 = ((size_t)UINTMAX_C(0));
    (void)nl_local_3;
    uint8_t nl_loan_result_14;
    {
        const nl_type_10 *const nl_local_4 = &nl_local_1;
        (void)nl_local_4;
        const nl_type_10 *const nl_actual_17_0 = nl_local_4;
        const nl_read_span_type_10 nl_span_17 = { nl_actual_17_0->elements, 3 };
        (void)nl_span_17;
        const nl_read_span_type_10 nl_local_5 = nl_span_17;
        (void)nl_local_5;
        const nl_read_span_type_10 nl_actual_49_0 = nl_local_5;
        size_t nl_block_result_21;
        {
            {
                size_t *const nl_local_6 = &nl_local_3;
                (void)nl_local_6;
                const size_t nl_read_27 = *nl_local_6;
                const size_t nl_int_29_0 = nl_read_27;
                const size_t nl_int_29_1 = ((size_t)UINTMAX_C(1));
                const size_t nl_binary_29 = (size_t)((uintmax_t)nl_int_29_0 + (uintmax_t)nl_int_29_1);
                const size_t nl_incoming_24 = nl_binary_29;
                *nl_local_6 = nl_incoming_24;
            }
            nl_block_result_21 = nl_local_2;
        }
        const size_t nl_actual_49_1 = nl_block_result_21;
        size_t nl_block_result_32;
        {
            {
                size_t *const nl_local_7 = &nl_local_3;
                (void)nl_local_7;
                const size_t nl_read_38 = *nl_local_7;
                const size_t nl_int_40_0 = nl_read_38;
                const size_t nl_int_40_1 = ((size_t)UINTMAX_C(1));
                const size_t nl_binary_40 = (size_t)((uintmax_t)nl_int_40_0 + (uintmax_t)nl_int_40_1);
                const size_t nl_incoming_35 = nl_binary_40;
                *nl_local_7 = nl_incoming_35;
            }
            {
                size_t *const nl_local_8 = &nl_local_2;
                (void)nl_local_8;
                const size_t nl_incoming_44 = ((size_t)UINTMAX_C(0));
                *nl_local_8 = nl_incoming_44;
            }
            nl_block_result_32 = ((size_t)UINTMAX_C(2));
        }
        const size_t nl_actual_49_2 = nl_block_result_32;
        const nl_read_span_type_10 nl_span_49 = { nl_actual_49_2 ? nl_actual_49_0.data + nl_actual_49_1 : NULL, nl_actual_49_2 };
        (void)nl_span_49;
        const nl_read_span_type_10 nl_local_9 = nl_span_49;
        (void)nl_local_9;
        const nl_read_span_type_10 nl_actual_53_0 = nl_local_9;
        const size_t nl_span_length_53 = nl_actual_53_0.length;
        const size_t nl_local_10 = nl_span_length_53;
        (void)nl_local_10;
        const _Bool nl_binary_58 = nl_local_10 == ((size_t)UINTMAX_C(2));
        if (!(nl_binary_58)) {
            fputs("NewLang: assertion failed\n", stderr);
            abort();
        }
        const nl_read_span_type_10 nl_actual_74_0 = nl_local_9;
        const size_t nl_actual_74_1 = nl_local_10;
        size_t nl_block_result_63;
        {
            {
                size_t *const nl_local_11 = &nl_local_3;
                (void)nl_local_11;
                const size_t nl_read_69 = *nl_local_11;
                const size_t nl_int_71_0 = nl_read_69;
                const size_t nl_int_71_1 = ((size_t)UINTMAX_C(1));
                const size_t nl_binary_71 = (size_t)((uintmax_t)nl_int_71_0 + (uintmax_t)nl_int_71_1);
                const size_t nl_incoming_66 = nl_binary_71;
                *nl_local_11 = nl_incoming_66;
            }
            nl_block_result_63 = ((size_t)UINTMAX_C(0));
        }
        const size_t nl_actual_74_2 = nl_block_result_63;
        const nl_read_span_type_10 nl_span_74 = { nl_actual_74_2 ? nl_actual_74_0.data + nl_actual_74_1 : NULL, nl_actual_74_2 };
        (void)nl_span_74;
        const nl_read_span_type_10 nl_local_12 = nl_span_74;
        (void)nl_local_12;
        const nl_read_span_type_10 nl_actual_78_0 = nl_local_12;
        const size_t nl_span_length_78 = nl_actual_78_0.length;
        const size_t nl_local_13 = nl_span_length_78;
        (void)nl_local_13;
        const _Bool nl_binary_83 = nl_local_13 == ((size_t)UINTMAX_C(0));
        if (!(nl_binary_83)) {
            fputs("NewLang: assertion failed\n", stderr);
            abort();
        }
        const nl_read_span_type_10 nl_actual_88_0 = nl_local_9;
        const size_t nl_actual_88_1 = ((size_t)UINTMAX_C(1));
        const uint8_t *const nl_span_88 = nl_actual_88_0.data + nl_actual_88_1;
        (void)nl_span_88;
        const uint8_t nl_read_89 = *nl_span_88;
        nl_loan_result_14 = nl_read_89;
    }
    const uint8_t nl_local_14 = nl_loan_result_14;
    (void)nl_local_14;
    const uint8_t nl_int_94_0 = nl_local_14;
    const uint8_t nl_int_94_1 = 97;
    const _Bool nl_binary_94 = (_Bool)((uintmax_t)nl_int_94_0 == (uintmax_t)nl_int_94_1);
    if (!(nl_binary_94)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const _Bool nl_binary_99 = nl_local_3 == ((size_t)UINTMAX_C(3));
    if (!(nl_binary_99)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const _Bool nl_binary_104 = nl_local_2 == ((size_t)UINTMAX_C(0));
    if (!(nl_binary_104)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const size_t nl_actual_107_0 = nl_local_3;
    size_t nl_block_result_109;
    {
        {
            size_t *const nl_local_15 = &nl_local_3;
            (void)nl_local_15;
            const size_t nl_incoming_112 = ((size_t)UINTMAX_C(4));
            *nl_local_15 = nl_incoming_112;
        }
        nl_block_result_109 = ((size_t)UINTMAX_C(0));
    }
    const size_t nl_actual_107_1 = nl_block_result_109;
    const size_t nl_call_107 = nl_fn_10(nl_actual_107_0, nl_actual_107_1);
    const size_t nl_local_18 = nl_call_107;
    (void)nl_local_18;
    const _Bool nl_binary_121 = nl_local_18 == ((size_t)UINTMAX_C(3));
    if (!(nl_binary_121)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const _Bool nl_binary_126 = nl_local_3 == ((size_t)UINTMAX_C(4));
    if (!(nl_binary_126)) {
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
