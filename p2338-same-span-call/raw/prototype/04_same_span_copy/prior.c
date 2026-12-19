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
static uint8_t nl_fn_10(const nl_type_10 nl_local_26, const size_t nl_local_27);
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
        const size_t nl_local_8 = nl_local_3;
        (void)nl_local_8;
        const size_t nl_int_20_0 = nl_local_8;
        const nl_write_span_type_10 nl_actual_19_0 = nl_local_7;
        const size_t nl_span_length_19 = nl_actual_19_0.length;
        const size_t nl_int_20_1 = nl_span_length_19;
        const _Bool nl_binary_20 = (_Bool)((uintmax_t)nl_int_20_0 < (uintmax_t)nl_int_20_1);
        if (nl_binary_20) {
            const nl_write_span_type_10 nl_actual_5_0 = nl_local_7;
            const size_t nl_actual_5_1 = nl_local_8;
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

static uint8_t nl_fn_10(const nl_type_10 nl_local_26, const size_t nl_local_27)
{
    (void)nl_local_26;
    (void)nl_local_27;
    uint8_t nl_loan_result_2;
    {
        const nl_type_10 *const nl_local_28 = &nl_local_26;
        (void)nl_local_28;
        const nl_type_10 *const nl_actual_5_0 = nl_local_28;
        const nl_read_span_type_10 nl_span_5 = { nl_actual_5_0->elements, 3 };
        (void)nl_span_5;
        const nl_read_span_type_10 nl_local_29 = nl_span_5;
        (void)nl_local_29;
        const size_t nl_int_11_0 = nl_local_27;
        const nl_read_span_type_10 nl_actual_10_0 = nl_local_29;
        const size_t nl_span_length_10 = nl_actual_10_0.length;
        const size_t nl_int_11_1 = nl_span_length_10;
        const _Bool nl_binary_11 = (_Bool)((uintmax_t)nl_int_11_0 < (uintmax_t)nl_int_11_1);
        uint8_t nl_if_value_2_12;
        if (nl_binary_11) {
            const nl_read_span_type_10 nl_actual_4_0 = nl_local_29;
            const size_t nl_actual_4_1 = nl_local_27;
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
    const size_t nl_actual_8_1 = ((size_t)UINTMAX_C(0));
    const uint8_t nl_actual_8_2 = 72;
    const nl_type_10 nl_call_8 = nl_fn_12(nl_actual_8_0, nl_actual_8_1, nl_actual_8_2);
    const nl_type_10 nl_local_9 = nl_call_8;
    (void)nl_local_9;
    const nl_type_10 nl_actual_14_0 = nl_local_9;
    const size_t nl_actual_14_1 = ((size_t)UINTMAX_C(2));
    const uint8_t nl_actual_14_2 = 199;
    const nl_type_10 nl_call_14 = nl_fn_12(nl_actual_14_0, nl_actual_14_1, nl_actual_14_2);
    const nl_type_10 nl_local_17 = nl_call_14;
    (void)nl_local_17;
    const nl_type_10 nl_actual_20_0 = nl_local_17;
    const size_t nl_actual_20_1 = ((size_t)UINTMAX_C(1));
    const uint8_t nl_actual_20_2 = 97;
    const nl_type_10 nl_call_20 = nl_fn_12(nl_actual_20_0, nl_actual_20_1, nl_actual_20_2);
    const nl_type_10 nl_local_25 = nl_call_20;
    (void)nl_local_25;
    const nl_type_10 nl_actual_26_0 = nl_local_9;
    const size_t nl_actual_26_1 = ((size_t)UINTMAX_C(0));
    const uint8_t nl_call_26 = nl_fn_10(nl_actual_26_0, nl_actual_26_1);
    const uint8_t nl_local_30 = nl_call_26;
    (void)nl_local_30;
    const uint8_t nl_int_33_0 = nl_local_30;
    const uint8_t nl_int_33_1 = 31;
    const _Bool nl_binary_33 = (_Bool)((uintmax_t)nl_int_33_0 == (uintmax_t)nl_int_33_1);
    if (!(nl_binary_33)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const nl_type_10 nl_actual_36_0 = nl_local_9;
    const size_t nl_actual_36_1 = ((size_t)UINTMAX_C(1));
    const uint8_t nl_call_36 = nl_fn_10(nl_actual_36_0, nl_actual_36_1);
    const uint8_t nl_local_35 = nl_call_36;
    (void)nl_local_35;
    const uint8_t nl_int_43_0 = nl_local_35;
    const uint8_t nl_int_43_1 = 72;
    const _Bool nl_binary_43 = (_Bool)((uintmax_t)nl_int_43_0 == (uintmax_t)nl_int_43_1);
    if (!(nl_binary_43)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const nl_type_10 nl_actual_46_0 = nl_local_9;
    const size_t nl_actual_46_1 = ((size_t)UINTMAX_C(2));
    const uint8_t nl_call_46 = nl_fn_10(nl_actual_46_0, nl_actual_46_1);
    const uint8_t nl_local_40 = nl_call_46;
    (void)nl_local_40;
    const uint8_t nl_int_53_0 = nl_local_40;
    const uint8_t nl_int_53_1 = 89;
    const _Bool nl_binary_53 = (_Bool)((uintmax_t)nl_int_53_0 == (uintmax_t)nl_int_53_1);
    if (!(nl_binary_53)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const nl_type_10 nl_actual_56_0 = nl_local_17;
    const size_t nl_actual_56_1 = ((size_t)UINTMAX_C(0));
    const uint8_t nl_call_56 = nl_fn_10(nl_actual_56_0, nl_actual_56_1);
    const uint8_t nl_local_45 = nl_call_56;
    (void)nl_local_45;
    const uint8_t nl_int_63_0 = nl_local_45;
    const uint8_t nl_int_63_1 = 31;
    const _Bool nl_binary_63 = (_Bool)((uintmax_t)nl_int_63_0 == (uintmax_t)nl_int_63_1);
    if (!(nl_binary_63)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const nl_type_10 nl_actual_66_0 = nl_local_17;
    const size_t nl_actual_66_1 = ((size_t)UINTMAX_C(1));
    const uint8_t nl_call_66 = nl_fn_10(nl_actual_66_0, nl_actual_66_1);
    const uint8_t nl_local_50 = nl_call_66;
    (void)nl_local_50;
    const uint8_t nl_int_73_0 = nl_local_50;
    const uint8_t nl_int_73_1 = 72;
    const _Bool nl_binary_73 = (_Bool)((uintmax_t)nl_int_73_0 == (uintmax_t)nl_int_73_1);
    if (!(nl_binary_73)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const nl_type_10 nl_actual_76_0 = nl_local_17;
    const size_t nl_actual_76_1 = ((size_t)UINTMAX_C(2));
    const uint8_t nl_call_76 = nl_fn_10(nl_actual_76_0, nl_actual_76_1);
    const uint8_t nl_local_55 = nl_call_76;
    (void)nl_local_55;
    const uint8_t nl_int_83_0 = nl_local_55;
    const uint8_t nl_int_83_1 = 89;
    const _Bool nl_binary_83 = (_Bool)((uintmax_t)nl_int_83_0 == (uintmax_t)nl_int_83_1);
    if (!(nl_binary_83)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const nl_type_10 nl_actual_86_0 = nl_local_25;
    const size_t nl_actual_86_1 = ((size_t)UINTMAX_C(0));
    const uint8_t nl_call_86 = nl_fn_10(nl_actual_86_0, nl_actual_86_1);
    const uint8_t nl_local_60 = nl_call_86;
    (void)nl_local_60;
    const uint8_t nl_int_93_0 = nl_local_60;
    const uint8_t nl_int_93_1 = 31;
    const _Bool nl_binary_93 = (_Bool)((uintmax_t)nl_int_93_0 == (uintmax_t)nl_int_93_1);
    if (!(nl_binary_93)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const nl_type_10 nl_actual_96_0 = nl_local_25;
    const size_t nl_actual_96_1 = ((size_t)UINTMAX_C(1));
    const uint8_t nl_call_96 = nl_fn_10(nl_actual_96_0, nl_actual_96_1);
    const uint8_t nl_local_65 = nl_call_96;
    (void)nl_local_65;
    const uint8_t nl_int_103_0 = nl_local_65;
    const uint8_t nl_int_103_1 = 72;
    const _Bool nl_binary_103 = (_Bool)((uintmax_t)nl_int_103_0 == (uintmax_t)nl_int_103_1);
    if (!(nl_binary_103)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const nl_type_10 nl_actual_106_0 = nl_local_25;
    const size_t nl_actual_106_1 = ((size_t)UINTMAX_C(2));
    const uint8_t nl_call_106 = nl_fn_10(nl_actual_106_0, nl_actual_106_1);
    const uint8_t nl_local_70 = nl_call_106;
    (void)nl_local_70;
    const uint8_t nl_int_113_0 = nl_local_70;
    const uint8_t nl_int_113_1 = 97;
    const _Bool nl_binary_113 = (_Bool)((uintmax_t)nl_int_113_0 == (uintmax_t)nl_int_113_1);
    if (!(nl_binary_113)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const nl_type_10 nl_actual_116_0 = nl_local_1;
    const size_t nl_actual_116_1 = ((size_t)UINTMAX_C(0));
    const uint8_t nl_call_116 = nl_fn_10(nl_actual_116_0, nl_actual_116_1);
    const uint8_t nl_local_75 = nl_call_116;
    (void)nl_local_75;
    const uint8_t nl_int_123_0 = nl_local_75;
    const uint8_t nl_int_123_1 = 31;
    const _Bool nl_binary_123 = (_Bool)((uintmax_t)nl_int_123_0 == (uintmax_t)nl_int_123_1);
    if (!(nl_binary_123)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const nl_type_10 nl_actual_126_0 = nl_local_1;
    const size_t nl_actual_126_1 = ((size_t)UINTMAX_C(1));
    const uint8_t nl_call_126 = nl_fn_10(nl_actual_126_0, nl_actual_126_1);
    const uint8_t nl_local_80 = nl_call_126;
    (void)nl_local_80;
    const uint8_t nl_int_133_0 = nl_local_80;
    const uint8_t nl_int_133_1 = 54;
    const _Bool nl_binary_133 = (_Bool)((uintmax_t)nl_int_133_0 == (uintmax_t)nl_int_133_1);
    if (!(nl_binary_133)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const nl_type_10 nl_actual_136_0 = nl_local_1;
    const size_t nl_actual_136_1 = ((size_t)UINTMAX_C(2));
    const uint8_t nl_call_136 = nl_fn_10(nl_actual_136_0, nl_actual_136_1);
    const uint8_t nl_local_85 = nl_call_136;
    (void)nl_local_85;
    const uint8_t nl_int_143_0 = nl_local_85;
    const uint8_t nl_int_143_1 = 89;
    const _Bool nl_binary_143 = (_Bool)((uintmax_t)nl_int_143_0 == (uintmax_t)nl_int_143_1);
    if (!(nl_binary_143)) {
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
