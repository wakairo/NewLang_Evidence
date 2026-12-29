#if defined(__GNUC__) && !defined(__clang__) && (__GNUC__ < 14 || (__GNUC__ == 14 && __GNUC_MINOR__ < 2))
#error "NewLang C17 requires GCC 14.2 or later, or Clang; older GCC can miscompile valid C (PR114207)"
#endif
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdlib.h>
#include <stddef.h>
typedef struct { uintptr_t f0, f1; } nl_grant_bundle;
/* Preserve actual allocator outcomes through host optimization. */
static void *(*volatile nl_allocate_one)(size_t) = malloc;
static void (*volatile nl_release_one)(void *) = free;
typedef struct { uint8_t tag; union { uint8_t variant_2; }; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 2 && _Alignof(nl_type_10) == 1 && offsetof(nl_type_10, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_10, variant_2) == 1 && sizeof(uint8_t) == 1 && _Alignof(uint8_t) == 1, "NewLang payload target layout");
static void nl_fn_10_1(const nl_type_10 nl_local_1);
static void nl_fn_10_2(const nl_type_10 nl_local_9);
static void nl_fn_10_3(const nl_type_10 nl_local_14);
static void nl_fn_11(void);

static void nl_fn_10_1(const nl_type_10 nl_local_1)
{
    (void)nl_local_1;
    const nl_type_10 nl_matched_1_3 = nl_local_1;
    switch (nl_matched_1_3.tag) {
    case 1: {
        return;
    }
    default: abort();
    }
}

static void nl_fn_10_2(const nl_type_10 nl_local_9)
{
    (void)nl_local_9;
    const nl_type_10 nl_matched_1_3 = nl_local_9;
    switch (nl_matched_1_3.tag) {
    case 2: {
        const uint8_t nl_local_10 = nl_matched_1_3.variant_2;
        (void)nl_local_10;
        return;
    }
    default: abort();
    }
}

static void nl_fn_10_3(const nl_type_10 nl_local_14)
{
    (void)nl_local_14;
    const nl_type_10 nl_matched_1_3 = nl_local_14;
    switch (nl_matched_1_3.tag) {
    case 2: {
        const uint8_t nl_local_15 = nl_matched_1_3.variant_2;
        (void)nl_local_15;
        return;
    }
    default: abort();
    }
}

static void nl_fn_11(void)
{
    _Static_assert(sizeof(uint8_t) == 1 && _Alignof(uint8_t) == 1 && _Alignof(max_align_t) >= 1, "grant layout");
    const uintptr_t nl_grant_3 = (uintptr_t)nl_allocate_one(sizeof(uint8_t));
    if (!nl_grant_3) {
        nl_type_10 nl_result_4 = {.tag = 1};
        const nl_type_10 nl_actual_3_0 = nl_result_4;
        nl_fn_10_1(nl_actual_3_0);
    } else {
        const nl_grant_bundle nl_local_1 = {nl_grant_3, nl_grant_3};
        (void)nl_local_1;
        const nl_grant_bundle nl_pattern_4 = nl_local_1;
        const uintptr_t nl_local_2 = nl_pattern_4.f0;
        (void)nl_local_2;
        const uintptr_t nl_local_3 = nl_pattern_4.f1;
        (void)nl_local_3;
        const uintptr_t nl_local_4 = nl_local_3;
        (void)nl_local_4;
        const uint8_t nl_local_5 = 0;
        (void)nl_local_5;
        const uint8_t nl_local_6 = 0;
        (void)nl_local_6;
        uintptr_t nl_loan_result_17;
        {
            *(uint8_t *)nl_local_4 = 1;
            nl_loan_result_17 = nl_local_4;
        }
        const uintptr_t nl_local_8 = nl_loan_result_17;
        (void)nl_local_8;
        nl_type_10 nl_result_27 = {.tag = 2, .variant_2 = nl_local_5};
        const nl_type_10 nl_actual_25_0 = nl_result_27;
        nl_fn_10_2(nl_actual_25_0);
        uintptr_t nl_loan_result_29;
        {
            nl_loan_result_29 = nl_local_8;
        }
        const uintptr_t nl_local_12 = nl_loan_result_29;
        (void)nl_local_12;
        const uintptr_t nl_local_13 = nl_local_12;
        (void)nl_local_13;
        nl_type_10 nl_result_42 = {.tag = 2, .variant_2 = nl_local_6};
        const nl_type_10 nl_actual_40_0 = nl_result_42;
        nl_fn_10_3(nl_actual_40_0);
        nl_release_one((void *)nl_local_2);
    }
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
