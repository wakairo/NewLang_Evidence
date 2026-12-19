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
static nl_type_10 nl_fn_12(const nl_type_10 nl_local_2, const size_t nl_local_3, const uint8_t nl_local_4);
static uint8_t nl_fn_10(const nl_type_10 nl_local_16, const size_t nl_local_17);
static void nl_fn_11(void);

static nl_type_10 nl_fn_12(const nl_type_10 nl_local_2, const size_t nl_local_3, const uint8_t nl_local_4)
{
    (void)nl_local_2;
    (void)nl_local_3;
    (void)nl_local_4;
    nl_type_10 nl_local_5 = nl_local_2;
    (void)nl_local_5;
    {
        nl_type_10 *const nl_local_6 = &nl_local_5;
        (void)nl_local_6;
        nl_type_10 *const nl_actual_8_0 = nl_local_6;
        const nl_write_span_type_10 nl_span_8 = { nl_actual_8_0->elements, 3 };
        (void)nl_span_8;
        const nl_write_span_type_10 nl_actual_11_0 = nl_span_8;
        const size_t nl_actual_11_1 = ((size_t)UINTMAX_C(1));
        const size_t nl_actual_11_2 = ((size_t)UINTMAX_C(2));
        const nl_write_span_type_10 nl_span_11 = { nl_actual_11_2 ? nl_actual_11_0.data + nl_actual_11_1 : NULL, nl_actual_11_2 };
        (void)nl_span_11;
        const nl_write_span_type_10 nl_local_7 = nl_span_11;
        (void)nl_local_7;
        const size_t nl_int_17_0 = nl_local_3;
        const nl_write_span_type_10 nl_actual_16_0 = nl_local_7;
        const size_t nl_span_length_16 = nl_actual_16_0.length;
        const size_t nl_int_17_1 = nl_span_length_16;
        const _Bool nl_binary_17 = (_Bool)((uintmax_t)nl_int_17_0 < (uintmax_t)nl_int_17_1);
        if (nl_binary_17) {
            const nl_write_span_type_10 nl_actual_5_0 = nl_local_7;
            const size_t nl_actual_5_1 = nl_local_3;
            uint8_t *const nl_span_5 = nl_actual_5_0.data + nl_actual_5_1;
            (void)nl_span_5;
            const uint8_t nl_incoming_2 = nl_local_4;
            const uint8_t nl_replace_old_2 = *nl_span_5;
            *nl_span_5 = nl_incoming_2;
            (void)nl_replace_old_2;
        } else {
        }
    }
    return nl_local_5;
}

static uint8_t nl_fn_10(const nl_type_10 nl_local_16, const size_t nl_local_17)
{
    (void)nl_local_16;
    (void)nl_local_17;
    uint8_t nl_loan_result_2;
    {
        const nl_type_10 *const nl_local_18 = &nl_local_16;
        (void)nl_local_18;
        const nl_type_10 *const nl_actual_5_0 = nl_local_18;
        const nl_read_span_type_10 nl_span_5 = { nl_actual_5_0->elements, 3 };
        (void)nl_span_5;
        const nl_read_span_type_10 nl_local_19 = nl_span_5;
        (void)nl_local_19;
        const size_t nl_int_11_0 = nl_local_17;
        const nl_read_span_type_10 nl_actual_10_0 = nl_local_19;
        const size_t nl_span_length_10 = nl_actual_10_0.length;
        const size_t nl_int_11_1 = nl_span_length_10;
        const _Bool nl_binary_11 = (_Bool)((uintmax_t)nl_int_11_0 < (uintmax_t)nl_int_11_1);
        uint8_t nl_if_value_2_12;
        if (nl_binary_11) {
            const nl_read_span_type_10 nl_actual_4_0 = nl_local_19;
            const size_t nl_actual_4_1 = nl_local_17;
            const uint8_t *const nl_span_4 = nl_actual_4_0.data + nl_actual_4_1;
            (void)nl_span_4;
            const uint8_t nl_read_5 = *nl_span_4;
            nl_if_value_2_12 = nl_read_5;
        } else {
            nl_if_value_2_12 = 0;
        }
        nl_loan_result_2 = nl_if_value_2_12;
    }
    return nl_loan_result_2;
}

static void nl_fn_11(void)
{
    const uint8_t nl_element_3 = 31;
    const uint8_t nl_element_4 = 54;
    const uint8_t nl_element_5 = 89;
    const nl_type_10 nl_array_2 = { .elements = { nl_element_3, nl_element_4, nl_element_5, } };
    const nl_type_10 nl_local_1 = nl_array_2;
    (void)nl_local_1;
    const nl_type_10 nl_actual_8_0 = nl_local_1;
    const size_t nl_actual_8_1 = ((size_t)UINTMAX_C(2));
    const uint8_t nl_actual_8_2 = 199;
    const nl_type_10 nl_call_8 = nl_fn_12(nl_actual_8_0, nl_actual_8_1, nl_actual_8_2);
    const nl_type_10 nl_local_8 = nl_call_8;
    (void)nl_local_8;
    const nl_type_10 nl_actual_14_0 = nl_local_8;
    const size_t nl_actual_14_1 = ((size_t)UINTMAX_C(0));
    const uint8_t nl_actual_14_2 = 72;
    const nl_type_10 nl_call_14 = nl_fn_12(nl_actual_14_0, nl_actual_14_1, nl_actual_14_2);
    const nl_type_10 nl_local_15 = nl_call_14;
    (void)nl_local_15;
    const nl_type_10 nl_actual_20_0 = nl_local_8;
    const size_t nl_actual_20_1 = ((size_t)UINTMAX_C(0));
    const uint8_t nl_call_20 = nl_fn_10(nl_actual_20_0, nl_actual_20_1);
    const uint8_t nl_local_20 = nl_call_20;
    (void)nl_local_20;
    const uint8_t nl_int_27_0 = nl_local_20;
    const uint8_t nl_int_27_1 = 31;
    const _Bool nl_binary_27 = (_Bool)((uintmax_t)nl_int_27_0 == (uintmax_t)nl_int_27_1);
    if (!(nl_binary_27)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const nl_type_10 nl_actual_30_0 = nl_local_8;
    const size_t nl_actual_30_1 = ((size_t)UINTMAX_C(1));
    const uint8_t nl_call_30 = nl_fn_10(nl_actual_30_0, nl_actual_30_1);
    const uint8_t nl_local_25 = nl_call_30;
    (void)nl_local_25;
    const uint8_t nl_int_37_0 = nl_local_25;
    const uint8_t nl_int_37_1 = 54;
    const _Bool nl_binary_37 = (_Bool)((uintmax_t)nl_int_37_0 == (uintmax_t)nl_int_37_1);
    if (!(nl_binary_37)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const nl_type_10 nl_actual_40_0 = nl_local_8;
    const size_t nl_actual_40_1 = ((size_t)UINTMAX_C(2));
    const uint8_t nl_call_40 = nl_fn_10(nl_actual_40_0, nl_actual_40_1);
    const uint8_t nl_local_30 = nl_call_40;
    (void)nl_local_30;
    const uint8_t nl_int_47_0 = nl_local_30;
    const uint8_t nl_int_47_1 = 89;
    const _Bool nl_binary_47 = (_Bool)((uintmax_t)nl_int_47_0 == (uintmax_t)nl_int_47_1);
    if (!(nl_binary_47)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const nl_type_10 nl_actual_50_0 = nl_local_15;
    const size_t nl_actual_50_1 = ((size_t)UINTMAX_C(0));
    const uint8_t nl_call_50 = nl_fn_10(nl_actual_50_0, nl_actual_50_1);
    const uint8_t nl_local_35 = nl_call_50;
    (void)nl_local_35;
    const uint8_t nl_int_57_0 = nl_local_35;
    const uint8_t nl_int_57_1 = 31;
    const _Bool nl_binary_57 = (_Bool)((uintmax_t)nl_int_57_0 == (uintmax_t)nl_int_57_1);
    if (!(nl_binary_57)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const nl_type_10 nl_actual_60_0 = nl_local_15;
    const size_t nl_actual_60_1 = ((size_t)UINTMAX_C(1));
    const uint8_t nl_call_60 = nl_fn_10(nl_actual_60_0, nl_actual_60_1);
    const uint8_t nl_local_40 = nl_call_60;
    (void)nl_local_40;
    const uint8_t nl_int_67_0 = nl_local_40;
    const uint8_t nl_int_67_1 = 72;
    const _Bool nl_binary_67 = (_Bool)((uintmax_t)nl_int_67_0 == (uintmax_t)nl_int_67_1);
    if (!(nl_binary_67)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const nl_type_10 nl_actual_70_0 = nl_local_15;
    const size_t nl_actual_70_1 = ((size_t)UINTMAX_C(2));
    const uint8_t nl_call_70 = nl_fn_10(nl_actual_70_0, nl_actual_70_1);
    const uint8_t nl_local_45 = nl_call_70;
    (void)nl_local_45;
    const uint8_t nl_int_77_0 = nl_local_45;
    const uint8_t nl_int_77_1 = 89;
    const _Bool nl_binary_77 = (_Bool)((uintmax_t)nl_int_77_0 == (uintmax_t)nl_int_77_1);
    if (!(nl_binary_77)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const nl_type_10 nl_actual_80_0 = nl_local_1;
    const size_t nl_actual_80_1 = ((size_t)UINTMAX_C(0));
    const uint8_t nl_call_80 = nl_fn_10(nl_actual_80_0, nl_actual_80_1);
    const uint8_t nl_local_50 = nl_call_80;
    (void)nl_local_50;
    const uint8_t nl_int_87_0 = nl_local_50;
    const uint8_t nl_int_87_1 = 31;
    const _Bool nl_binary_87 = (_Bool)((uintmax_t)nl_int_87_0 == (uintmax_t)nl_int_87_1);
    if (!(nl_binary_87)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const nl_type_10 nl_actual_90_0 = nl_local_1;
    const size_t nl_actual_90_1 = ((size_t)UINTMAX_C(1));
    const uint8_t nl_call_90 = nl_fn_10(nl_actual_90_0, nl_actual_90_1);
    const uint8_t nl_local_55 = nl_call_90;
    (void)nl_local_55;
    const uint8_t nl_int_97_0 = nl_local_55;
    const uint8_t nl_int_97_1 = 54;
    const _Bool nl_binary_97 = (_Bool)((uintmax_t)nl_int_97_0 == (uintmax_t)nl_int_97_1);
    if (!(nl_binary_97)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const nl_type_10 nl_actual_100_0 = nl_local_1;
    const size_t nl_actual_100_1 = ((size_t)UINTMAX_C(2));
    const uint8_t nl_call_100 = nl_fn_10(nl_actual_100_0, nl_actual_100_1);
    const uint8_t nl_local_60 = nl_call_100;
    (void)nl_local_60;
    const uint8_t nl_int_107_0 = nl_local_60;
    const uint8_t nl_int_107_1 = 89;
    const _Bool nl_binary_107 = (_Bool)((uintmax_t)nl_int_107_0 == (uintmax_t)nl_int_107_1);
    if (!(nl_binary_107)) {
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
