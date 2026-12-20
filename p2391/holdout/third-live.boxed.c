#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
typedef struct { void *address; } nl_grant_box;
typedef struct { nl_grant_box *f0, *f1; } nl_type_16;
_Static_assert(sizeof(_Bool) == 1 && _Alignof(_Bool) == 1, "NewLang bool target layout");
typedef struct { uint8_t f0; uint8_t f1; uint8_t f2; _Bool f3; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 4 && _Alignof(nl_type_11) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_11, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_11, f1) == 1, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_11, f2) == 2, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_11, f3) == 3, "NewLang nominal field layout");
typedef struct { uint8_t f0; uint8_t f1; uint8_t f2; } nl_type_12;
_Static_assert(sizeof(nl_type_12) == 3 && _Alignof(nl_type_12) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_12, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_12, f1) == 1, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_12, f2) == 2, "NewLang nominal field layout");
typedef struct { uint8_t f0; } nl_type_13;
_Static_assert(sizeof(nl_type_13) == 1 && _Alignof(nl_type_13) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_13, f0) == 0, "NewLang nominal field layout");
typedef struct { uint8_t f0; uint8_t f1; } nl_type_14;
_Static_assert(sizeof(nl_type_14) == 2 && _Alignof(nl_type_14) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_14, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_14, f1) == 1, "NewLang nominal field layout");
typedef struct { uint8_t f0; nl_type_12 f1; } nl_type_15;
_Static_assert(sizeof(nl_type_15) == 4 && _Alignof(nl_type_15) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_15, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_15, f1) == 1, "NewLang nominal field layout");
typedef struct { uint8_t tag; union { nl_type_12 variant_1; }; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 4 && _Alignof(nl_type_10) == 1 && offsetof(nl_type_10, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_10, variant_1) == 1 && sizeof(nl_type_12) == 3 && _Alignof(nl_type_12) == 1, "NewLang payload target layout");
static uint8_t nl_fn_13(const uint8_t nl_local_34);
static nl_type_10 nl_fn_11(const nl_type_13 nl_local_32, const nl_type_14 nl_local_33);
static nl_type_10 nl_fn_14(const nl_type_11 nl_local_10);
static nl_type_15 nl_fn_10(const nl_type_11 nl_local_8, const nl_type_12 nl_local_9);
static void nl_fn_15(const nl_type_11 nl_local_4, const uint8_t nl_local_5, const nl_type_12 nl_local_6);
static void nl_fn_12(void);

static uint8_t nl_fn_13(const uint8_t nl_local_34)
{
    (void)nl_local_34;
    uint8_t nl_match_value_1_3;
    _Static_assert(sizeof(uint8_t) == 1 && _Alignof(uint8_t) == 1 && _Alignof(max_align_t) >= 1, "grant layout");
    nl_grant_box nl_grant_3 = {malloc(sizeof(uint8_t))};
    if (!nl_grant_3.address) {
        nl_match_value_1_3 = nl_local_34;
    } else {
        const nl_type_16 nl_local_35 = {&nl_grant_3, &nl_grant_3};
        (void)nl_local_35;
        const nl_type_16 nl_pattern_4 = nl_local_35;
        nl_grant_box *const nl_local_36 = nl_pattern_4.f0;
        (void)nl_local_36;
        nl_grant_box *const nl_local_37 = nl_pattern_4.f1;
        (void)nl_local_37;
        nl_grant_box *const nl_local_38 = nl_local_37;
        (void)nl_local_38;
        const uint8_t nl_local_39 = 0;
        (void)nl_local_39;
        nl_grant_box * nl_loan_result_14;
        {
            *(uint8_t *)nl_local_38->address = nl_local_34;
            nl_loan_result_14 = nl_local_38;
        }
        nl_grant_box *const nl_local_41 = nl_loan_result_14;
        (void)nl_local_41;
        uint8_t nl_loan_result_22;
        {
            const uint8_t *const nl_grant_ref_26 = (const uint8_t *)nl_local_41->address;
            const uint8_t *const nl_local_43 = nl_grant_ref_26;
            (void)nl_local_43;
            const uint8_t nl_read_30 = *nl_local_43;
            nl_loan_result_22 = nl_read_30;
        }
        const uint8_t nl_local_44 = nl_loan_result_22;
        (void)nl_local_44;
        nl_grant_box * nl_loan_result_33;
        {
            nl_loan_result_33 = nl_local_41;
        }
        nl_grant_box *const nl_local_46 = nl_loan_result_33;
        (void)nl_local_46;
        nl_grant_box *const nl_local_47 = nl_local_46;
        (void)nl_local_47;
        free(nl_local_36->address);
        nl_local_36->address = NULL;
        nl_match_value_1_3 = nl_local_44;
    }
    return nl_match_value_1_3;
}

static nl_type_10 nl_fn_11(const nl_type_13 nl_local_32, const nl_type_14 nl_local_33)
{
    (void)nl_local_32;
    (void)nl_local_33;
    const uint8_t nl_actual_3_0 = nl_local_32.f0;
    const uint8_t nl_call_3 = nl_fn_13(nl_actual_3_0);
    const uint8_t nl_member_5 = nl_call_3;
    const uint8_t nl_member_7 = nl_local_33.f0;
    const uint8_t nl_member_9 = nl_local_33.f1;
    const nl_type_12 nl_product_2 = { .f0 = nl_member_5, .f1 = nl_member_7, .f2 = nl_member_9, };
    nl_type_10 nl_result_10 = {.tag = 1, .variant_1 = nl_product_2};
    return nl_result_10;
}

static nl_type_10 nl_fn_14(const nl_type_11 nl_local_10)
{
    (void)nl_local_10;
    nl_type_10 nl_match_value_1_3;
    _Static_assert(sizeof(nl_type_13) == 1 && _Alignof(nl_type_13) == 1 && _Alignof(max_align_t) >= 1, "grant layout");
    nl_grant_box nl_grant_3 = {malloc(sizeof(nl_type_13))};
    if (!nl_grant_3.address) {
        nl_type_10 nl_result_3 = {.tag = 2};
        nl_match_value_1_3 = nl_result_3;
    } else {
        const nl_type_16 nl_local_11 = {&nl_grant_3, &nl_grant_3};
        (void)nl_local_11;
        const nl_type_16 nl_pattern_4 = nl_local_11;
        nl_grant_box *const nl_local_12 = nl_pattern_4.f0;
        (void)nl_local_12;
        nl_grant_box *const nl_local_13 = nl_pattern_4.f1;
        (void)nl_local_13;
        nl_grant_box *const nl_local_14 = nl_local_12;
        (void)nl_local_14;
        nl_grant_box *const nl_local_15 = nl_local_13;
        (void)nl_local_15;
        const uint8_t nl_local_16 = 0;
        (void)nl_local_16;
        nl_grant_box * nl_loan_result_17;
        {
            const uint8_t nl_member_23 = nl_local_10.f0;
            const nl_type_13 nl_product_21 = { .f0 = nl_member_23, };
            *(nl_type_13 *)nl_local_15->address = nl_product_21;
            nl_loan_result_17 = nl_local_15;
        }
        nl_grant_box *const nl_local_18 = nl_loan_result_17;
        (void)nl_local_18;
        nl_type_10 nl_match_value_2_28;
        _Static_assert(sizeof(nl_type_14) == 2 && _Alignof(nl_type_14) == 1 && _Alignof(max_align_t) >= 1, "grant layout");
        nl_grant_box nl_grant_28 = {malloc(sizeof(nl_type_14))};
        if (!nl_grant_28.address) {
            nl_type_10 nl_result_3 = {.tag = 3};
            nl_match_value_2_28 = nl_result_3;
        } else {
            const nl_type_16 nl_local_19 = {&nl_grant_28, &nl_grant_28};
            (void)nl_local_19;
            const nl_type_16 nl_pattern_4 = nl_local_19;
            nl_grant_box *const nl_local_20 = nl_pattern_4.f0;
            (void)nl_local_20;
            nl_grant_box *const nl_local_21 = nl_pattern_4.f1;
            (void)nl_local_21;
            nl_grant_box *const nl_local_22 = nl_local_21;
            (void)nl_local_22;
            const uint8_t nl_local_23 = 0;
            (void)nl_local_23;
            nl_grant_box * nl_loan_result_14;
            {
                const uint8_t nl_member_20 = nl_local_10.f1;
                const uint8_t nl_member_22 = nl_local_10.f2;
                const nl_type_14 nl_product_18 = { .f0 = nl_member_20, .f1 = nl_member_22, };
                *(nl_type_14 *)nl_local_22->address = nl_product_18;
                nl_loan_result_14 = nl_local_22;
            }
            nl_grant_box *const nl_local_25 = nl_loan_result_14;
            (void)nl_local_25;
            nl_type_13 nl_loan_result_26;
            {
                const nl_type_13 *const nl_grant_ref_30 = (const nl_type_13 *)nl_local_18->address;
                const nl_type_13 *const nl_local_27 = nl_grant_ref_30;
                (void)nl_local_27;
                const nl_type_13 nl_read_34 = *nl_local_27;
                nl_loan_result_26 = nl_read_34;
            }
            const nl_type_13 nl_local_28 = nl_loan_result_26;
            (void)nl_local_28;
            nl_type_14 nl_loan_result_37;
            {
                const nl_type_14 *const nl_grant_ref_41 = (const nl_type_14 *)nl_local_25->address;
                const nl_type_14 *const nl_local_30 = nl_grant_ref_41;
                (void)nl_local_30;
                const nl_type_14 nl_read_45 = *nl_local_30;
                nl_loan_result_37 = nl_read_45;
            }
            const nl_type_14 nl_local_31 = nl_loan_result_37;
            (void)nl_local_31;
            const nl_type_13 nl_actual_48_0 = nl_local_28;
            const nl_type_14 nl_actual_48_1 = nl_local_31;
            const nl_type_10 nl_call_48 = nl_fn_11(nl_actual_48_0, nl_actual_48_1);
            const nl_type_10 nl_local_35 = nl_call_48;
            (void)nl_local_35;
            nl_grant_box * nl_loan_result_53;
            {
                nl_loan_result_53 = nl_local_25;
            }
            nl_grant_box *const nl_local_37 = nl_loan_result_53;
            (void)nl_local_37;
            nl_grant_box *const nl_local_38 = nl_local_37;
            (void)nl_local_38;
            free(nl_local_20->address);
            nl_local_20->address = NULL;
            nl_match_value_2_28 = nl_local_35;
        }
        const nl_type_10 nl_local_19 = nl_match_value_2_28;
        (void)nl_local_19;
        nl_grant_box * nl_loan_result_31;
        {
            nl_loan_result_31 = nl_local_18;
        }
        nl_grant_box *const nl_local_21 = nl_loan_result_31;
        (void)nl_local_21;
        nl_grant_box *const nl_local_22 = nl_local_21;
        (void)nl_local_22;
        free(nl_local_14->address);
        nl_local_14->address = NULL;
        nl_match_value_1_3 = nl_local_19;
    }
    return nl_match_value_1_3;
}

static nl_type_15 nl_fn_10(const nl_type_11 nl_local_8, const nl_type_12 nl_local_9)
{
    (void)nl_local_8;
    (void)nl_local_9;
    const nl_type_11 nl_actual_2_0 = nl_local_8;
    const nl_type_10 nl_call_2 = nl_fn_14(nl_actual_2_0);
    const nl_type_10 nl_matched_1_4 = nl_call_2;
    nl_type_15 nl_match_value_1_4;
    switch (nl_matched_1_4.tag) {
    case 1: {
        const nl_type_12 nl_local_11 = nl_matched_1_4.variant_1;
        (void)nl_local_11;
        const uint8_t nl_member_4 = 0;
        const nl_type_12 nl_member_6 = nl_local_11;
        const nl_type_15 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, };
        nl_match_value_1_4 = nl_product_2;
        break;
    }
    case 2: {
        const uint8_t nl_member_4 = 1;
        const nl_type_12 nl_member_6 = nl_local_9;
        const nl_type_15 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, };
        nl_match_value_1_4 = nl_product_2;
        break;
    }
    case 3: {
        const uint8_t nl_member_4 = 2;
        const nl_type_12 nl_member_6 = nl_local_9;
        const nl_type_15 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, };
        nl_match_value_1_4 = nl_product_2;
        break;
    }
    case 4: {
        const uint8_t nl_member_4 = 3;
        const nl_type_12 nl_member_6 = nl_local_9;
        const nl_type_15 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, };
        nl_match_value_1_4 = nl_product_2;
        break;
    }
    default: abort();
    }
    return nl_match_value_1_4;
}

static void nl_fn_15(const nl_type_11 nl_local_4, const uint8_t nl_local_5, const nl_type_12 nl_local_6)
{
    (void)nl_local_4;
    (void)nl_local_5;
    (void)nl_local_6;
    const uint8_t nl_member_4 = 3;
    const uint8_t nl_member_6 = 8;
    const uint8_t nl_member_8 = 1;
    const nl_type_12 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, .f2 = nl_member_8, };
    const nl_type_12 nl_local_7 = nl_product_2;
    (void)nl_local_7;
    const nl_type_11 nl_actual_11_0 = nl_local_4;
    const nl_type_12 nl_actual_11_1 = nl_local_7;
    const nl_type_15 nl_call_11 = nl_fn_10(nl_actual_11_0, nl_actual_11_1);
    const nl_type_15 nl_local_11 = nl_call_11;
    (void)nl_local_11;
    const nl_type_12 nl_local_12 = nl_local_11.f1;
    (void)nl_local_12;
    const uint8_t nl_int_21_0 = nl_local_11.f0;
    const uint8_t nl_int_21_1 = nl_local_5;
    const _Bool nl_binary_21 = (_Bool)((uintmax_t)nl_int_21_0 == (uintmax_t)nl_int_21_1);
    if (!(nl_binary_21)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_26_0 = nl_local_12.f0;
    const uint8_t nl_int_26_1 = nl_local_6.f0;
    const _Bool nl_binary_26 = (_Bool)((uintmax_t)nl_int_26_0 == (uintmax_t)nl_int_26_1);
    if (!(nl_binary_26)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_31_0 = nl_local_12.f1;
    const uint8_t nl_int_31_1 = nl_local_6.f1;
    const _Bool nl_binary_31 = (_Bool)((uintmax_t)nl_int_31_0 == (uintmax_t)nl_int_31_1);
    if (!(nl_binary_31)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_36_0 = nl_local_12.f2;
    const uint8_t nl_int_36_1 = nl_local_6.f2;
    const _Bool nl_binary_36 = (_Bool)((uintmax_t)nl_int_36_0 == (uintmax_t)nl_int_36_1);
    if (!(nl_binary_36)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_41_0 = nl_local_7.f0;
    const uint8_t nl_int_41_1 = 3;
    const _Bool nl_binary_41 = (_Bool)((uintmax_t)nl_int_41_0 == (uintmax_t)nl_int_41_1);
    if (!(nl_binary_41)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_46_0 = nl_local_7.f1;
    const uint8_t nl_int_46_1 = 8;
    const _Bool nl_binary_46 = (_Bool)((uintmax_t)nl_int_46_0 == (uintmax_t)nl_int_46_1);
    if (!(nl_binary_46)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    const uint8_t nl_int_51_0 = nl_local_7.f2;
    const uint8_t nl_int_51_1 = 1;
    const _Bool nl_binary_51 = (_Bool)((uintmax_t)nl_int_51_0 == (uintmax_t)nl_int_51_1);
    if (!(nl_binary_51)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    return;
}

static void nl_fn_12(void)
{
    const uint8_t nl_member_4 = 46;
    const uint8_t nl_member_6 = 31;
    const uint8_t nl_member_8 = 2;
    const _Bool nl_member_10 = ((_Bool)1);
    const nl_type_11 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, .f2 = nl_member_8, .f3 = nl_member_10, };
    const nl_type_11 nl_local_1 = nl_product_2;
    (void)nl_local_1;
    const uint8_t nl_member_15 = 3;
    const uint8_t nl_member_17 = 8;
    const uint8_t nl_member_19 = 1;
    const nl_type_12 nl_product_13 = { .f0 = nl_member_15, .f1 = nl_member_17, .f2 = nl_member_19, };
    const nl_type_12 nl_local_2 = nl_product_13;
    (void)nl_local_2;
    const uint8_t nl_member_24 = 46;
    const uint8_t nl_member_26 = 31;
    const uint8_t nl_member_28 = 2;
    const nl_type_12 nl_product_22 = { .f0 = nl_member_24, .f1 = nl_member_26, .f2 = nl_member_28, };
    const nl_type_12 nl_local_3 = nl_product_22;
    (void)nl_local_3;
    const nl_type_11 nl_actual_31_0 = nl_local_1;
    const uint8_t nl_actual_31_1 = 1;
    const nl_type_12 nl_actual_31_2 = nl_local_2;
    nl_fn_15(nl_actual_31_0, nl_actual_31_1, nl_actual_31_2);
    const nl_type_11 nl_actual_36_0 = nl_local_1;
    const uint8_t nl_actual_36_1 = 2;
    const nl_type_12 nl_actual_36_2 = nl_local_2;
    nl_fn_15(nl_actual_36_0, nl_actual_36_1, nl_actual_36_2);
    const nl_type_11 nl_actual_41_0 = nl_local_1;
    const uint8_t nl_actual_41_1 = 0;
    const nl_type_12 nl_actual_41_2 = nl_local_3;
    nl_fn_15(nl_actual_41_0, nl_actual_41_1, nl_actual_41_2);
    return;
}

int main(void)
{
    nl_fn_12();
    return 0;
}
