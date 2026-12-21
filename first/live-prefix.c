#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
_Static_assert(UINT16_MAX == 65535 && sizeof(uint16_t) == 2 && _Alignof(uint16_t) == 2, "NewLang requires the checked u16 target layout");
#include <stddef.h>
typedef struct { void *address; } nl_grant_box;
typedef struct { nl_grant_box *f0, *f1; } nl_grant_bundle;
/* Preserve actual allocator outcomes through host optimization. */
static void *(*volatile nl_allocate_one)(size_t) = malloc;
static void (*volatile nl_release_one)(void *) = free;
typedef struct { uint8_t f0; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 1 && _Alignof(nl_type_11) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_11, f0) == 0, "NewLang nominal field layout");
typedef struct { uint16_t f0; uint8_t f1; } nl_type_12;
_Static_assert(sizeof(nl_type_12) == 4 && _Alignof(nl_type_12) == 2, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_12, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_12, f1) == 2, "NewLang nominal field layout");
static uint16_t nl_fn_10(void);
static void nl_fn_12(const uint16_t nl_local_1);
static void nl_fn_11(void);

static uint16_t nl_fn_10(void)
{
    uint16_t nl_match_value_1_3;
    _Static_assert(sizeof(nl_type_11) == 1 && _Alignof(nl_type_11) == 1 && _Alignof(max_align_t) >= 1, "grant layout");
    nl_grant_box nl_grant_3 = {nl_allocate_one(sizeof(nl_type_11))};
    if (!nl_grant_3.address) {
        return ((uint16_t)UINT16_C(5));
    } else {
        const nl_grant_bundle nl_local_2 = {&nl_grant_3, &nl_grant_3};
        (void)nl_local_2;
        const nl_grant_bundle nl_pattern_4 = nl_local_2;
        nl_grant_box *const nl_local_3 = nl_pattern_4.f0;
        (void)nl_local_3;
        nl_grant_box *const nl_local_4 = nl_pattern_4.f1;
        (void)nl_local_4;
        nl_grant_box *const nl_local_5 = nl_local_3;
        (void)nl_local_5;
        nl_grant_box *const nl_local_6 = nl_local_4;
        (void)nl_local_6;
        uint16_t nl_match_value_2_14;
        _Static_assert(sizeof(nl_type_12) == 4 && _Alignof(nl_type_12) == 2 && _Alignof(max_align_t) >= 2, "grant layout");
        nl_grant_box nl_grant_14 = {nl_allocate_one(sizeof(nl_type_12))};
        if (!nl_grant_14.address) {
            nl_release_one(nl_local_5->address);
            nl_local_5->address = NULL;
            return ((uint16_t)UINT16_C(39));
        } else {
            const nl_grant_bundle nl_local_7 = {&nl_grant_14, &nl_grant_14};
            (void)nl_local_7;
            const nl_grant_bundle nl_pattern_4 = nl_local_7;
            nl_grant_box *const nl_local_8 = nl_pattern_4.f0;
            (void)nl_local_8;
            nl_grant_box *const nl_local_9 = nl_pattern_4.f1;
            (void)nl_local_9;
            nl_grant_box *const nl_local_10 = nl_local_9;
            (void)nl_local_10;
            const uint8_t nl_local_11 = 0;
            (void)nl_local_11;
            nl_grant_box * nl_loan_result_14;
            {
                const uint16_t nl_member_20 = ((uint16_t)UINT16_C(569));
                const uint8_t nl_member_22 = 61;
                const nl_type_12 nl_product_18 = { .f0 = nl_member_20, .f1 = nl_member_22, };
                *(nl_type_12 *)nl_local_10->address = nl_product_18;
                nl_loan_result_14 = nl_local_10;
            }
            nl_grant_box *const nl_local_13 = nl_loan_result_14;
            (void)nl_local_13;
            nl_type_12 nl_loan_result_26;
            {
                const nl_type_12 *const nl_grant_ref_30 = (const nl_type_12 *)nl_local_13->address;
                const nl_type_12 nl_read_31 = *nl_grant_ref_30;
                nl_loan_result_26 = nl_read_31;
            }
            const nl_type_12 nl_local_15 = nl_loan_result_26;
            (void)nl_local_15;
            nl_grant_box * nl_loan_result_34;
            {
                nl_loan_result_34 = nl_local_13;
            }
            nl_grant_box *const nl_local_17 = nl_loan_result_34;
            (void)nl_local_17;
            nl_grant_box *const nl_local_18 = nl_local_17;
            (void)nl_local_18;
            nl_release_one(nl_local_8->address);
            nl_local_8->address = NULL;
            const uint8_t nl_int_54_0 = nl_local_15.f1;
            const uint8_t nl_int_54_1 = 61;
            const _Bool nl_binary_54 = (_Bool)((uintmax_t)nl_int_54_0 == (uintmax_t)nl_int_54_1);
            if (!(nl_binary_54)) {
                fputs("NewLang: assertion failed\n", stderr);
                abort();
            }
            nl_release_one(nl_local_5->address);
            nl_local_5->address = NULL;
            nl_match_value_2_14 = nl_local_15.f0;
        }
        const uint16_t nl_local_7 = nl_match_value_2_14;
        (void)nl_local_7;
        nl_match_value_1_3 = nl_local_7;
    }
    return nl_match_value_1_3;
}

static void nl_fn_12(const uint16_t nl_local_1)
{
    (void)nl_local_1;
    const uint16_t nl_call_2 = nl_fn_10();
    const uint16_t nl_local_2 = nl_call_2;
    (void)nl_local_2;
    const uint16_t nl_int_7_0 = nl_local_2;
    const uint16_t nl_int_7_1 = nl_local_1;
    const _Bool nl_binary_7 = (_Bool)((uintmax_t)nl_int_7_0 == (uintmax_t)nl_int_7_1);
    if (!(nl_binary_7)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    return;
}

static void nl_fn_11(void)
{
    const uint16_t nl_actual_2_0 = ((uint16_t)UINT16_C(5));
    nl_fn_12(nl_actual_2_0);
    const uint16_t nl_actual_5_0 = ((uint16_t)UINT16_C(39));
    nl_fn_12(nl_actual_5_0);
    const uint16_t nl_actual_8_0 = ((uint16_t)UINT16_C(569));
    nl_fn_12(nl_actual_8_0);
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
