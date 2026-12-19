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
static void nl_fn_10(void);

static void nl_fn_10(void)
{
    const uint8_t nl_element_3 = 12;
    const uint8_t nl_element_4 = 63;
    const uint8_t nl_element_5 = 108;
    const nl_type_10 nl_array_2 = { .elements = { nl_element_3, nl_element_4, nl_element_5, } };
    const nl_type_10 nl_local_1 = nl_array_2;
    (void)nl_local_1;
    nl_type_10 nl_local_2 = nl_local_1;
    (void)nl_local_2;
    size_t nl_local_3 = ((size_t)UINTMAX_C(1));
    (void)nl_local_3;
    uint8_t nl_loan_result_14;
    {
        nl_type_10 *const nl_local_4 = &nl_local_2;
        (void)nl_local_4;
        nl_type_10 *const nl_actual_17_0 = nl_local_4;
        const nl_write_span_type_10 nl_span_17 = { nl_actual_17_0->elements, 3 };
        (void)nl_span_17;
        const nl_write_span_type_10 nl_actual_27_0 = nl_span_17;
        const size_t nl_actual_27_1 = nl_local_3;
        size_t nl_block_result_19;
        {
            {
                size_t *const nl_local_5 = &nl_local_3;
                (void)nl_local_5;
                const size_t nl_incoming_22 = ((size_t)UINTMAX_C(0));
                *nl_local_5 = nl_incoming_22;
            }
            nl_block_result_19 = ((size_t)UINTMAX_C(1));
        }
        const size_t nl_actual_27_2 = nl_block_result_19;
        const nl_write_span_type_10 nl_span_27 = { nl_actual_27_2 ? nl_actual_27_0.data + nl_actual_27_1 : NULL, nl_actual_27_2 };
        (void)nl_span_27;
        const nl_write_span_type_10 nl_local_6 = nl_span_27;
        (void)nl_local_6;
        const nl_write_span_type_10 nl_actual_33_0 = nl_local_6;
        const size_t nl_actual_33_1 = ((size_t)UINTMAX_C(0));
        uint8_t *const nl_span_33 = nl_actual_33_0.data + nl_actual_33_1;
        (void)nl_span_33;
        uint8_t nl_block_result_34;
        {
            {
                size_t *const nl_local_7 = &nl_local_3;
                (void)nl_local_7;
                const size_t nl_incoming_37 = ((size_t)UINTMAX_C(2));
                *nl_local_7 = nl_incoming_37;
            }
            nl_block_result_34 = 45;
        }
        const uint8_t nl_incoming_30 = nl_block_result_34;
        const uint8_t nl_replace_old_30 = *nl_span_33;
        *nl_span_33 = nl_incoming_30;
        nl_loan_result_14 = nl_replace_old_30;
    }
    const uint8_t nl_local_8 = nl_loan_result_14;
    (void)nl_local_8;
    uint8_t nl_loan_result_44;
    {
        const nl_type_10 *const nl_local_9 = &nl_local_2;
        (void)nl_local_9;
        const nl_type_10 *const nl_actual_47_0 = nl_local_9;
        const nl_read_span_type_10 nl_span_47 = { nl_actual_47_0->elements, 3 };
        (void)nl_span_47;
        const nl_read_span_type_10 nl_actual_49_0 = nl_span_47;
        const size_t nl_actual_49_1 = ((size_t)UINTMAX_C(0));
        const uint8_t *const nl_span_49 = nl_actual_49_0.data + nl_actual_49_1;
        (void)nl_span_49;
        const uint8_t nl_read_50 = *nl_span_49;
        nl_loan_result_44 = nl_read_50;
    }
    const uint8_t nl_local_10 = nl_loan_result_44;
    (void)nl_local_10;
    uint8_t nl_loan_result_53;
    {
        const nl_type_10 *const nl_local_11 = &nl_local_2;
        (void)nl_local_11;
        const nl_type_10 *const nl_actual_56_0 = nl_local_11;
        const nl_read_span_type_10 nl_span_56 = { nl_actual_56_0->elements, 3 };
        (void)nl_span_56;
        const nl_read_span_type_10 nl_actual_58_0 = nl_span_56;
        const size_t nl_actual_58_1 = ((size_t)UINTMAX_C(1));
        const uint8_t *const nl_span_58 = nl_actual_58_0.data + nl_actual_58_1;
        (void)nl_span_58;
        const uint8_t nl_read_59 = *nl_span_58;
        nl_loan_result_53 = nl_read_59;
    }
    const uint8_t nl_local_12 = nl_loan_result_53;
    (void)nl_local_12;
    uint8_t nl_loan_result_62;
    {
        const nl_type_10 *const nl_local_13 = &nl_local_2;
        (void)nl_local_13;
        const nl_type_10 *const nl_actual_65_0 = nl_local_13;
        const nl_read_span_type_10 nl_span_65 = { nl_actual_65_0->elements, 3 };
        (void)nl_span_65;
        const nl_read_span_type_10 nl_actual_67_0 = nl_span_65;
        const size_t nl_actual_67_1 = ((size_t)UINTMAX_C(2));
        const uint8_t *const nl_span_67 = nl_actual_67_0.data + nl_actual_67_1;
        (void)nl_span_67;
        const uint8_t nl_read_68 = *nl_span_67;
        nl_loan_result_62 = nl_read_68;
    }
    const uint8_t nl_local_14 = nl_loan_result_62;
    (void)nl_local_14;
    uint8_t nl_loan_result_71;
    {
        const nl_type_10 *const nl_local_15 = &nl_local_1;
        (void)nl_local_15;
        const nl_type_10 *const nl_actual_74_0 = nl_local_15;
        const nl_read_span_type_10 nl_span_74 = { nl_actual_74_0->elements, 3 };
        (void)nl_span_74;
        const nl_read_span_type_10 nl_actual_76_0 = nl_span_74;
        const size_t nl_actual_76_1 = ((size_t)UINTMAX_C(1));
        const uint8_t *const nl_span_76 = nl_actual_76_0.data + nl_actual_76_1;
        (void)nl_span_76;
        const uint8_t nl_read_77 = *nl_span_76;
        nl_loan_result_71 = nl_read_77;
    }
    const uint8_t nl_local_16 = nl_loan_result_71;
    (void)nl_local_16;
    const uint8_t nl_int_82_0 = nl_local_8;
    const uint8_t nl_int_82_1 = 63;
    const _Bool nl_binary_82 = (_Bool)((uintmax_t)nl_int_82_0 == (uintmax_t)nl_int_82_1);
    if (!(nl_binary_82)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_87_0 = nl_local_10;
    const uint8_t nl_int_87_1 = 12;
    const _Bool nl_binary_87 = (_Bool)((uintmax_t)nl_int_87_0 == (uintmax_t)nl_int_87_1);
    if (!(nl_binary_87)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_92_0 = nl_local_12;
    const uint8_t nl_int_92_1 = 45;
    const _Bool nl_binary_92 = (_Bool)((uintmax_t)nl_int_92_0 == (uintmax_t)nl_int_92_1);
    if (!(nl_binary_92)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_97_0 = nl_local_14;
    const uint8_t nl_int_97_1 = 108;
    const _Bool nl_binary_97 = (_Bool)((uintmax_t)nl_int_97_0 == (uintmax_t)nl_int_97_1);
    if (!(nl_binary_97)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_102_0 = nl_local_16;
    const uint8_t nl_int_102_1 = 63;
    const _Bool nl_binary_102 = (_Bool)((uintmax_t)nl_int_102_0 == (uintmax_t)nl_int_102_1);
    if (!(nl_binary_102)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const _Bool nl_binary_107 = nl_local_3 == ((size_t)UINTMAX_C(2));
    if (!(nl_binary_107)) {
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
