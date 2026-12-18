#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
typedef struct { uint8_t f0; uint8_t f1; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 2 && _Alignof(nl_type_11) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_11, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_11, f1) == 1, "NewLang nominal field layout");
typedef struct { nl_type_11 f0; uint8_t f1; } nl_type_12;
_Static_assert(sizeof(nl_type_12) == 3 && _Alignof(nl_type_12) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_12, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_12, f1) == 2, "NewLang nominal field layout");
typedef struct { uint8_t tag; union { nl_type_12 variant_2; nl_type_12 variant_3; }; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 4 && _Alignof(nl_type_10) == 1 && offsetof(nl_type_10, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_10, variant_2) == 1 && sizeof(nl_type_12) == 3 && _Alignof(nl_type_12) == 1, "NewLang payload target layout");
_Static_assert(offsetof(nl_type_10, variant_3) == 1 && sizeof(nl_type_12) == 3 && _Alignof(nl_type_12) == 1, "NewLang payload target layout");
static uint8_t nl_fn_11(nl_type_10 nl_local_2);
static void nl_fn_10(void);

static uint8_t nl_fn_11(nl_type_10 nl_local_2)
{
    (void)nl_local_2;
    uint8_t nl_loan_result_2;
    {
        const nl_type_10 *const nl_local_3 = &nl_local_2;
        (void)nl_local_3;
        const nl_type_10 *const nl_matched_2_5 = nl_local_3;
        uint8_t nl_match_value_2_5;
        switch (nl_matched_2_5->tag) {
        case 1: {
            nl_match_value_2_5 = 0;
            break;
        }
        case 2: {
            const nl_type_12 *const nl_local_4 = &nl_matched_2_5->variant_2;
            (void)nl_local_4;
            const nl_type_12 nl_read_3 = *nl_local_4;
            const nl_type_12 nl_local_5 = nl_read_3;
            (void)nl_local_5;
            const nl_type_11 nl_local_6 = nl_local_5.f0;
            (void)nl_local_6;
            nl_match_value_2_5 = nl_local_6.f0;
            break;
        }
        case 3: {
            nl_match_value_2_5 = 0;
            break;
        }
        default: abort();
        }
        nl_loan_result_2 = nl_match_value_2_5;
    }
    const uint8_t nl_local_7 = nl_loan_result_2;
    (void)nl_local_7;
    uint8_t nl_loan_result_17;
    {
        nl_type_10 *const nl_local_8 = &nl_local_2;
        (void)nl_local_8;
        nl_type_10 *const nl_matched_2_20 = nl_local_8;
        uint8_t nl_match_value_2_20;
        switch (nl_matched_2_20->tag) {
        case 1: {
            nl_match_value_2_20 = 0;
            break;
        }
        case 2: {
            nl_type_12 *const nl_local_9 = &nl_matched_2_20->variant_2;
            (void)nl_local_9;
            const uint8_t nl_member_7 = 3;
            const uint8_t nl_member_9 = 7;
            const nl_type_11 nl_product_5 = { .f0 = nl_member_7, .f1 = nl_member_9, };
            const nl_type_11 nl_member_10 = nl_product_5;
            const uint8_t nl_member_12 = 8;
            const nl_type_12 nl_product_4 = { .f0 = nl_member_10, .f1 = nl_member_12, };
            const nl_type_12 nl_incoming_2 = nl_product_4;
            const nl_type_12 nl_replace_old_2 = *nl_local_9;
            *nl_local_9 = nl_incoming_2;
            const nl_type_12 nl_local_10 = nl_replace_old_2;
            (void)nl_local_10;
            const nl_type_12 nl_read_16 = *nl_local_9;
            const nl_type_12 nl_local_11 = nl_read_16;
            (void)nl_local_11;
            const nl_type_11 nl_local_12 = nl_local_11.f0;
            (void)nl_local_12;
            const nl_type_11 nl_local_13 = nl_local_10.f0;
            (void)nl_local_13;
            const uint8_t nl_int_27_0 = nl_local_12.f0;
            const uint8_t nl_int_27_1 = 3;
            const _Bool nl_binary_27 = (_Bool)((uintmax_t)nl_int_27_0 == (uintmax_t)nl_int_27_1);
            if (!(nl_binary_27)) {
                fputs("NewLang: assertion failed\n", stderr);
                abort();
            }
            const uint8_t nl_int_32_0 = nl_local_12.f1;
            const uint8_t nl_int_32_1 = 7;
            const _Bool nl_binary_32 = (_Bool)((uintmax_t)nl_int_32_0 == (uintmax_t)nl_int_32_1);
            if (!(nl_binary_32)) {
                fputs("NewLang: assertion failed\n", stderr);
                abort();
            }
            const uint8_t nl_int_37_0 = nl_local_11.f1;
            const uint8_t nl_int_37_1 = 8;
            const _Bool nl_binary_37 = (_Bool)((uintmax_t)nl_int_37_0 == (uintmax_t)nl_int_37_1);
            if (!(nl_binary_37)) {
                fputs("NewLang: assertion failed\n", stderr);
                abort();
            }
            const uint8_t nl_int_42_0 = nl_local_13.f1;
            const uint8_t nl_int_42_1 = 11;
            const _Bool nl_binary_42 = (_Bool)((uintmax_t)nl_int_42_0 == (uintmax_t)nl_int_42_1);
            if (!(nl_binary_42)) {
                fputs("NewLang: assertion failed\n", stderr);
                abort();
            }
            const uint8_t nl_int_47_0 = nl_local_10.f1;
            const uint8_t nl_int_47_1 = 12;
            const _Bool nl_binary_47 = (_Bool)((uintmax_t)nl_int_47_0 == (uintmax_t)nl_int_47_1);
            if (!(nl_binary_47)) {
                fputs("NewLang: assertion failed\n", stderr);
                abort();
            }
            nl_match_value_2_20 = nl_local_13.f0;
            break;
        }
        case 3: {
            nl_match_value_2_20 = 0;
            break;
        }
        default: abort();
        }
        nl_loan_result_17 = nl_match_value_2_20;
    }
    const uint8_t nl_local_14 = nl_loan_result_17;
    (void)nl_local_14;
    uint8_t nl_loan_result_73;
    {
        nl_type_10 *const nl_local_15 = &nl_local_2;
        (void)nl_local_15;
        nl_type_10 *const nl_matched_2_76 = nl_local_15;
        uint8_t nl_match_value_2_76;
        switch (nl_matched_2_76->tag) {
        case 1: {
            nl_match_value_2_76 = 0;
            break;
        }
        case 2: {
            nl_type_12 *const nl_local_16 = &nl_matched_2_76->variant_2;
            (void)nl_local_16;
            const uint8_t nl_member_7 = 4;
            const uint8_t nl_member_9 = 9;
            const nl_type_11 nl_product_5 = { .f0 = nl_member_7, .f1 = nl_member_9, };
            const nl_type_11 nl_member_10 = nl_product_5;
            const uint8_t nl_member_12 = 10;
            const nl_type_12 nl_product_4 = { .f0 = nl_member_10, .f1 = nl_member_12, };
            const nl_type_12 nl_incoming_2 = nl_product_4;
            *nl_local_16 = nl_incoming_2;
            const nl_type_12 nl_read_15 = *nl_local_16;
            const nl_type_12 nl_local_17 = nl_read_15;
            (void)nl_local_17;
            const nl_type_11 nl_local_18 = nl_local_17.f0;
            (void)nl_local_18;
            const uint8_t nl_int_23_0 = nl_local_18.f1;
            const uint8_t nl_int_23_1 = 9;
            const _Bool nl_binary_23 = (_Bool)((uintmax_t)nl_int_23_0 == (uintmax_t)nl_int_23_1);
            if (!(nl_binary_23)) {
                fputs("NewLang: assertion failed\n", stderr);
                abort();
            }
            const uint8_t nl_int_28_0 = nl_local_17.f1;
            const uint8_t nl_int_28_1 = 10;
            const _Bool nl_binary_28 = (_Bool)((uintmax_t)nl_int_28_0 == (uintmax_t)nl_int_28_1);
            if (!(nl_binary_28)) {
                fputs("NewLang: assertion failed\n", stderr);
                abort();
            }
            nl_match_value_2_76 = nl_local_18.f0;
            break;
        }
        case 3: {
            nl_match_value_2_76 = 0;
            break;
        }
        default: abort();
        }
        nl_loan_result_73 = nl_match_value_2_76;
    }
    const uint8_t nl_local_19 = nl_loan_result_73;
    (void)nl_local_19;
    nl_type_10 nl_loan_result_110;
    {
        nl_type_10 *const nl_local_20 = &nl_local_2;
        (void)nl_local_20;
        const uint8_t nl_member_117 = 6;
        const uint8_t nl_member_119 = 13;
        const nl_type_11 nl_product_115 = { .f0 = nl_member_117, .f1 = nl_member_119, };
        const nl_type_11 nl_member_120 = nl_product_115;
        const uint8_t nl_member_122 = 14;
        const nl_type_12 nl_product_114 = { .f0 = nl_member_120, .f1 = nl_member_122, };
        nl_type_10 nl_result_123 = {.tag = 2, .variant_2 = nl_product_114};
        const nl_type_10 nl_incoming_112 = nl_result_123;
        const nl_type_10 nl_replace_old_112 = *nl_local_20;
        *nl_local_20 = nl_incoming_112;
        nl_loan_result_110 = nl_replace_old_112;
    }
    const nl_type_10 nl_local_21 = nl_loan_result_110;
    (void)nl_local_21;
    uint8_t nl_loan_result_126;
    {
        const nl_type_10 *const nl_local_22 = &nl_local_2;
        (void)nl_local_22;
        const nl_type_10 *const nl_matched_2_129 = nl_local_22;
        uint8_t nl_match_value_2_129;
        switch (nl_matched_2_129->tag) {
        case 1: {
            nl_match_value_2_129 = 0;
            break;
        }
        case 2: {
            const nl_type_12 *const nl_local_23 = &nl_matched_2_129->variant_2;
            (void)nl_local_23;
            const nl_type_12 nl_read_3 = *nl_local_23;
            const nl_type_12 nl_local_24 = nl_read_3;
            (void)nl_local_24;
            const nl_type_11 nl_local_25 = nl_local_24.f0;
            (void)nl_local_25;
            const uint8_t nl_int_11_0 = nl_local_25.f1;
            const uint8_t nl_int_11_1 = 13;
            const _Bool nl_binary_11 = (_Bool)((uintmax_t)nl_int_11_0 == (uintmax_t)nl_int_11_1);
            if (!(nl_binary_11)) {
                fputs("NewLang: assertion failed\n", stderr);
                abort();
            }
            const uint8_t nl_int_16_0 = nl_local_24.f1;
            const uint8_t nl_int_16_1 = 14;
            const _Bool nl_binary_16 = (_Bool)((uintmax_t)nl_int_16_0 == (uintmax_t)nl_int_16_1);
            if (!(nl_binary_16)) {
                fputs("NewLang: assertion failed\n", stderr);
                abort();
            }
            nl_match_value_2_129 = nl_local_25.f0;
            break;
        }
        case 3: {
            nl_match_value_2_129 = 0;
            break;
        }
        default: abort();
        }
        nl_loan_result_126 = nl_match_value_2_129;
    }
    const uint8_t nl_local_26 = nl_loan_result_126;
    (void)nl_local_26;
    const nl_type_10 nl_matched_1_152 = nl_local_21;
    switch (nl_matched_1_152.tag) {
    case 1: {
        break;
    }
    case 2: {
        const nl_type_12 nl_local_27 = nl_matched_1_152.variant_2;
        (void)nl_local_27;
        const nl_type_11 nl_local_28 = nl_local_27.f0;
        (void)nl_local_28;
        const uint8_t nl_int_7_0 = nl_local_28.f0;
        const uint8_t nl_int_7_1 = 4;
        const _Bool nl_binary_7 = (_Bool)((uintmax_t)nl_int_7_0 == (uintmax_t)nl_int_7_1);
        if (!(nl_binary_7)) {
            fputs("NewLang: assertion failed\n", stderr);
            abort();
        }
        const uint8_t nl_int_12_0 = nl_local_28.f1;
        const uint8_t nl_int_12_1 = 9;
        const _Bool nl_binary_12 = (_Bool)((uintmax_t)nl_int_12_0 == (uintmax_t)nl_int_12_1);
        if (!(nl_binary_12)) {
            fputs("NewLang: assertion failed\n", stderr);
            abort();
        }
        const uint8_t nl_int_17_0 = nl_local_27.f1;
        const uint8_t nl_int_17_1 = 10;
        const _Bool nl_binary_17 = (_Bool)((uintmax_t)nl_int_17_0 == (uintmax_t)nl_int_17_1);
        if (!(nl_binary_17)) {
            fputs("NewLang: assertion failed\n", stderr);
            abort();
        }
        break;
    }
    case 3: {
        break;
    }
    default: abort();
    }
    const uint8_t nl_int_156_0 = nl_local_7;
    const uint8_t nl_int_156_1 = 2;
    const _Bool nl_binary_156 = (_Bool)((uintmax_t)nl_int_156_0 == (uintmax_t)nl_int_156_1);
    if (!(nl_binary_156)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_161_0 = nl_local_19;
    const uint8_t nl_int_161_1 = 4;
    const _Bool nl_binary_161 = (_Bool)((uintmax_t)nl_int_161_0 == (uintmax_t)nl_int_161_1);
    if (!(nl_binary_161)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_166_0 = nl_local_26;
    const uint8_t nl_int_166_1 = 6;
    const _Bool nl_binary_166 = (_Bool)((uintmax_t)nl_int_166_0 == (uintmax_t)nl_int_166_1);
    if (!(nl_binary_166)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    return nl_local_14;
}

static void nl_fn_10(void)
{
    const uint8_t nl_member_5 = 2;
    const uint8_t nl_member_7 = 11;
    const nl_type_11 nl_product_3 = { .f0 = nl_member_5, .f1 = nl_member_7, };
    const nl_type_11 nl_member_8 = nl_product_3;
    const uint8_t nl_member_10 = 12;
    const nl_type_12 nl_product_2 = { .f0 = nl_member_8, .f1 = nl_member_10, };
    nl_type_10 nl_result_11 = {.tag = 2, .variant_2 = nl_product_2};
    const nl_type_10 nl_local_1 = nl_result_11;
    (void)nl_local_1;
    const nl_type_10 nl_actual_14_0 = nl_local_1;
    const uint8_t nl_call_14 = nl_fn_11(nl_actual_14_0);
    const uint8_t nl_local_27 = nl_call_14;
    (void)nl_local_27;
    const uint8_t nl_int_20_0 = nl_local_27;
    const uint8_t nl_int_20_1 = 2;
    const _Bool nl_binary_20 = (_Bool)((uintmax_t)nl_int_20_0 == (uintmax_t)nl_int_20_1);
    if (!(nl_binary_20)) {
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
