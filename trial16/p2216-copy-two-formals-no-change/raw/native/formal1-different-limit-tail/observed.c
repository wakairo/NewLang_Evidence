#include <stdio.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

_Static_assert(sizeof(size_t) == 8, "NewLang usize target size");
_Static_assert(_Alignof(size_t) == 8, "NewLang usize target alignment");

#include <stddef.h>
typedef struct { uint8_t f0; size_t f1; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 16 && _Alignof(nl_type_10) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_10, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f1) == 8, "NewLang nominal field layout");
static nl_type_10 nl_fn_11(const nl_type_10 nl_local_3, nl_type_10 nl_local_4);
static void nl_fn_10(void);

static nl_type_10 nl_fn_11(const nl_type_10 nl_local_3, nl_type_10 nl_local_4)
{
    printf("entry %ju %ju %ju %ju %ju\n", (uintmax_t)(nl_local_3.f0), (uintmax_t)(nl_local_3.f1), (uintmax_t)(nl_local_4.f0), (uintmax_t)(nl_local_4.f1), (uintmax_t)(&nl_local_3 != &nl_local_4));

    (void)nl_local_3;
    (void)nl_local_4;
    size_t nl_loan_result_2;
    {
        size_t *const nl_local_5 = &nl_local_4.f1;
        const size_t nl_incoming_4 = ((size_t)UINTMAX_C(6197));
        const size_t nl_replace_old_4 = *nl_local_5;
        *nl_local_5 = nl_incoming_4;
    printf("change %ju %ju %ju\n", (uintmax_t)(1), (uintmax_t)(nl_replace_old_4), (uintmax_t)(*nl_local_5));

        const size_t nl_local_6 = nl_replace_old_4;
        (void)nl_local_6;
        nl_loan_result_2 = nl_local_6;
    }
    const size_t nl_local_7 = nl_loan_result_2;
    (void)nl_local_7;
    const size_t nl_local_8 = nl_local_7;
    (void)nl_local_8;
    const uint8_t nl_local_9 = nl_local_3.f0;
    (void)nl_local_9;
    const size_t nl_local_10 = nl_local_3.f1;
    (void)nl_local_10;

    printf("post %ju %ju %ju %ju %ju %ju %ju %ju\n", (uintmax_t)(nl_local_3.f0), (uintmax_t)(nl_local_3.f1), (uintmax_t)(nl_local_4.f0), (uintmax_t)(nl_local_4.f1), (uintmax_t)(nl_local_7), (uintmax_t)(nl_local_8), (uintmax_t)(nl_local_9), (uintmax_t)(nl_local_10));
    return nl_local_4;
}

static void nl_fn_10(void)
{
    const size_t nl_member_4 = ((size_t)UINTMAX_C(4109));
    const uint8_t nl_member_6 = 43;
    const nl_type_10 nl_product_2 = { .f1 = nl_member_4, .f0 = nl_member_6, };
    const nl_type_10 nl_local_1 = nl_product_2;
    (void)nl_local_1;
    const uint8_t nl_member_11 = 87;
    const size_t nl_member_13 = ((size_t)UINTMAX_C(8273));
    const nl_type_10 nl_product_9 = { .f0 = nl_member_11, .f1 = nl_member_13, };
    const nl_type_10 nl_local_2 = nl_product_9;
    (void)nl_local_2;
    const nl_type_10 nl_actual_16_0 = nl_local_1;
    const nl_type_10 nl_actual_16_1 = nl_local_2;

    printf("actual %ju %ju %ju %ju\n", (uintmax_t)(nl_actual_16_0.f0), (uintmax_t)(nl_actual_16_0.f1), (uintmax_t)(nl_actual_16_1.f0), (uintmax_t)(nl_actual_16_1.f1));
    const nl_type_10 nl_call_16 = nl_fn_11(nl_actual_16_0, nl_actual_16_1);
    const nl_type_10 nl_local_11 = nl_call_16;
    (void)nl_local_11;
    const uint8_t nl_local_12 = nl_local_11.f0;
    (void)nl_local_12;
    const size_t nl_local_13 = nl_local_11.f1;
    (void)nl_local_13;
    const uint8_t nl_local_14 = nl_local_1.f0;
    (void)nl_local_14;
    const size_t nl_local_15 = nl_local_1.f1;
    (void)nl_local_15;
    const uint8_t nl_local_16 = nl_local_2.f0;
    (void)nl_local_16;
    const size_t nl_local_17 = nl_local_2.f1;
    (void)nl_local_17;

    printf("caller %ju %ju %ju %ju %ju %ju %ju %ju\n", (uintmax_t)(nl_local_12), (uintmax_t)(nl_local_13), (uintmax_t)(nl_local_14), (uintmax_t)(nl_local_15), (uintmax_t)(nl_local_16), (uintmax_t)(nl_local_17), (uintmax_t)(&nl_local_1 != &nl_local_11), (uintmax_t)(&nl_local_2 != &nl_local_11));
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
