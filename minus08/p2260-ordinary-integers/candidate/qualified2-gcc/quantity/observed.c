#include <stdlib.h>
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

_Static_assert(sizeof(size_t) == 8, "NewLang usize target size");
_Static_assert(_Alignof(size_t) == 8, "NewLang usize target alignment");

#include <stddef.h>
typedef struct { size_t f0; uint8_t f1; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 16 && _Alignof(nl_type_10) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_10, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f1) == 8, "NewLang nominal field layout");
static size_t nl_fn_10(const size_t nl_local_5);
static size_t nl_fn_11(const size_t nl_local_7);
static void nl_fn_12(void);

static size_t nl_fn_10(const size_t nl_local_5)
{
    (void)nl_local_5;
    const size_t nl_binary_4 = nl_local_5 + ((size_t)UINTMAX_C(0));
    return nl_binary_4;
}

static size_t nl_fn_11(const size_t nl_local_7)
{
    (void)nl_local_7;
    size_t nl_block_result_2;
    {
        nl_block_result_2 = nl_local_7;
    }
    const size_t nl_int_5_0 = nl_block_result_2;
    const size_t nl_int_5_1 = ((size_t)UINTMAX_C(0));
    const size_t nl_binary_5 = (size_t)((uintmax_t)nl_int_5_0 + (uintmax_t)nl_int_5_1);
    return nl_binary_5;
}

static void nl_fn_12(void)
{
    const size_t nl_local_1 = ((size_t)UINTMAX_C(6));
    (void)nl_local_1;
    const size_t nl_binary_7 = ((size_t)UINTMAX_C(29)) / nl_local_1;
    const size_t nl_local_2 = nl_binary_7;
    if (nl_local_2 != 4) abort();
    (void)nl_local_2;
    const size_t nl_binary_12 = ((size_t)UINTMAX_C(29)) / ((size_t)UINTMAX_C(6));
    const size_t nl_local_3 = nl_binary_12;
    if (nl_local_3 != 4) abort();
    (void)nl_local_3;
    const size_t nl_binary_17 = ((size_t)UINTMAX_C(29)) % nl_local_1;
    const size_t nl_local_4 = nl_binary_17;
    if (nl_local_4 != 5) abort();
    (void)nl_local_4;
    const size_t nl_actual_20_0 = ((size_t)UINTMAX_C(250));
    const size_t nl_call_20 = nl_fn_10(nl_actual_20_0);
    const size_t nl_local_6 = nl_call_20;
    if (nl_local_6 != 250) abort();
    (void)nl_local_6;
    const size_t nl_actual_24_0 = ((size_t)UINTMAX_C(250));
    const size_t nl_call_24 = nl_fn_11(nl_actual_24_0);
    const size_t nl_local_8 = nl_call_24;
    if (nl_local_8 != 250) abort();
    (void)nl_local_8;
    const size_t nl_member_30 = ((size_t)UINTMAX_C(11));
    const uint8_t nl_member_32 = 43;
    const nl_type_10 nl_product_28 = { .f0 = nl_member_30, .f1 = nl_member_32, };
    nl_type_10 nl_local_9 = nl_product_28;
    (void)nl_local_9;
    const size_t nl_int_41_0 = nl_local_9.f0;
    size_t nl_loan_result_36;
    {
        size_t *const nl_local_10 = &nl_local_9.f0;
        (void)nl_local_10;
        const size_t nl_incoming_38 = ((size_t)UINTMAX_C(7));
        const size_t nl_replace_old_38 = *nl_local_10;
        *nl_local_10 = nl_incoming_38;
        nl_loan_result_36 = nl_replace_old_38;
    }
    const size_t nl_int_41_1 = nl_loan_result_36;
    const size_t nl_binary_41 = (size_t)((uintmax_t)nl_int_41_0 + (uintmax_t)nl_int_41_1);
    const size_t nl_local_11 = nl_binary_41;
    if (nl_local_11 != 22) abort();
    (void)nl_local_11;
    const size_t nl_local_12 = nl_local_9.f0;
    if (nl_local_12 != 7) abort();
    (void)nl_local_12;
    const uint8_t nl_local_13 = nl_local_9.f1;
    if (nl_local_13 != 43) abort();
    (void)nl_local_13;
    (void)nl_local_2;
    (void)nl_local_3;
    (void)nl_local_4;
    (void)nl_local_6;
    (void)nl_local_8;
    (void)nl_local_11;
    (void)nl_local_12;
    (void)nl_local_13;
    return;
}

int main(void)
{
    nl_fn_12();
    return 0;
}
