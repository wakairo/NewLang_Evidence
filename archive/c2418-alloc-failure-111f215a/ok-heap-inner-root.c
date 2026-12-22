#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
typedef struct { void *address; } nl_grant_box;
typedef struct { nl_grant_box *f0, *f1; } nl_grant_bundle;
/* Preserve actual allocator outcomes through host optimization. */
static void *(*volatile nl_allocate_one)(size_t) = malloc;
static void (*volatile nl_release_one)(void *) = free;
typedef struct { uint8_t f0; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 1 && _Alignof(nl_type_10) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_10, f0) == 0, "NewLang nominal field layout");
static uint8_t nl_fn_11(void);
static void nl_fn_10(void);

static uint8_t nl_fn_11(void)
{
    uint8_t nl_match_value_1_3;
    _Static_assert(sizeof(nl_type_10) == 1 && _Alignof(nl_type_10) == 1 && _Alignof(max_align_t) >= 1, "grant layout");
    nl_grant_box nl_grant_3 = {nl_allocate_one(sizeof(nl_type_10))};
    if (!nl_grant_3.address) {
        nl_match_value_1_3 = 0;
    } else {
        const nl_grant_bundle nl_local_1 = {&nl_grant_3, &nl_grant_3};
        (void)nl_local_1;
        const nl_grant_bundle nl_pattern_4 = nl_local_1;
        nl_grant_box *const nl_local_2 = nl_pattern_4.f0;
        (void)nl_local_2;
        nl_grant_box *const nl_local_3 = nl_pattern_4.f1;
        (void)nl_local_3;
        nl_grant_box *const nl_local_4 = nl_local_2;
        (void)nl_local_4;
        nl_grant_box *const nl_local_5 = nl_local_3;
        (void)nl_local_5;
        const uint8_t nl_local_6 = 0;
        (void)nl_local_6;
        nl_grant_box * nl_loan_result_17;
        {
            const uint8_t nl_member_23 = 7;
            const nl_type_10 nl_product_21 = { .f0 = nl_member_23, };
            *(nl_type_10 *)nl_local_5->address = nl_product_21;
            nl_loan_result_17 = nl_local_5;
        }
        nl_grant_box *const nl_local_8 = nl_loan_result_17;
        (void)nl_local_8;
        uint8_t nl_loan_result_27;
        {
            uint8_t nl_match_value_3_30;
            _Static_assert(sizeof(nl_type_10) == 1 && _Alignof(nl_type_10) == 1 && _Alignof(max_align_t) >= 1, "grant layout");
            nl_grant_box nl_grant_30 = {nl_allocate_one(sizeof(nl_type_10))};
            if (!nl_grant_30.address) {
                const nl_type_10 *const nl_grant_ref_5 = (const nl_type_10 *)nl_local_8->address;
                const nl_type_10 nl_read_6 = *nl_grant_ref_5;
                const nl_type_10 nl_local_10 = nl_read_6;
                (void)nl_local_10;
                nl_match_value_3_30 = nl_local_10.f0;
            } else {
                const nl_grant_bundle nl_local_10 = {&nl_grant_30, &nl_grant_30};
                (void)nl_local_10;
                const nl_grant_bundle nl_pattern_4 = nl_local_10;
                nl_grant_box *const nl_local_11 = nl_pattern_4.f0;
                (void)nl_local_11;
                nl_grant_box *const nl_local_12 = nl_pattern_4.f1;
                (void)nl_local_12;
                nl_grant_box *const nl_local_13 = nl_local_12;
                (void)nl_local_13;
                const uint8_t nl_local_14 = 0;
                (void)nl_local_14;
                nl_grant_box * nl_loan_result_14;
                {
                    const uint8_t nl_member_20 = 7;
                    const nl_type_10 nl_product_18 = { .f0 = nl_member_20, };
                    *(nl_type_10 *)nl_local_13->address = nl_product_18;
                    nl_loan_result_14 = nl_local_13;
                }
                nl_grant_box *const nl_local_16 = nl_loan_result_14;
                (void)nl_local_16;
                uint8_t nl_loan_result_24;
                {
                    const nl_type_10 *const nl_grant_ref_28 = (const nl_type_10 *)nl_local_8->address;
                    const nl_type_10 nl_read_29 = *nl_grant_ref_28;
                    const nl_type_10 nl_local_18 = nl_read_29;
                    (void)nl_local_18;
                    nl_type_10 *const nl_grant_ref_35 = (nl_type_10 *)nl_local_16->address;
                    const nl_type_10 nl_incoming_32 = nl_local_18;
                    const nl_type_10 nl_replace_old_32 = *nl_grant_ref_35;
                    *nl_grant_ref_35 = nl_incoming_32;
                    const nl_type_10 nl_local_19 = nl_replace_old_32;
                    (void)nl_local_19;
                    nl_loan_result_24 = nl_local_19.f0;
                }
                const uint8_t nl_local_20 = nl_loan_result_24;
                (void)nl_local_20;
                nl_grant_box * nl_loan_result_42;
                {
                    nl_loan_result_42 = nl_local_16;
                }
                nl_grant_box *const nl_local_22 = nl_loan_result_42;
                (void)nl_local_22;
                nl_grant_box *const nl_local_23 = nl_local_22;
                (void)nl_local_23;
                nl_release_one(nl_local_11->address);
                nl_local_11->address = NULL;
                nl_match_value_3_30 = nl_local_20;
            }
            nl_loan_result_27 = nl_match_value_3_30;
        }
        const uint8_t nl_local_10 = nl_loan_result_27;
        (void)nl_local_10;
        nl_grant_box * nl_loan_result_33;
        {
            nl_loan_result_33 = nl_local_8;
        }
        nl_grant_box *const nl_local_12 = nl_loan_result_33;
        (void)nl_local_12;
        nl_grant_box *const nl_local_13 = nl_local_12;
        (void)nl_local_13;
        nl_release_one(nl_local_4->address);
        nl_local_4->address = NULL;
        nl_match_value_1_3 = nl_local_10;
    }
    return nl_match_value_1_3;
}

static void nl_fn_10(void)
{
    const uint8_t nl_call_2 = nl_fn_11();
    const uint8_t nl_local_1 = nl_call_2;
    (void)nl_local_1;
    const uint8_t nl_int_7_0 = nl_local_1;
    const uint8_t nl_int_7_1 = 7;
    const _Bool nl_binary_7 = (_Bool)((uintmax_t)nl_int_7_0 == (uintmax_t)nl_int_7_1);
    if (!(nl_binary_7)) {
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
