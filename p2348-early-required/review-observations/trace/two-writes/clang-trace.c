#include <stddef.h>
static size_t review_phases;
static const size_t review_expected[] = { 3, 6, 9, 12, 15 };
#include <stdlib.h>
static unsigned seen_changes, seen_exits;
static unsigned selected_arm;
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

_Static_assert(sizeof(size_t) == 8, "NewLang usize target size");
_Static_assert(_Alignof(size_t) == 8, "NewLang usize target alignment");

#include <stddef.h>
typedef struct { uint8_t f0; uint8_t f1; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 2 && _Alignof(nl_type_10) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_10, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f1) == 1, "NewLang nominal field layout");
static void nl_fn_10(void);

static void nl_fn_10(void)
{
    const uint8_t nl_member_4 = 67;
    const uint8_t nl_member_6 = 203;
    const nl_type_10 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, };
    nl_type_10 nl_local_1 = nl_product_2;
    (void)nl_local_1;
    const size_t nl_local_2 = ((size_t)UINTMAX_C(36));
    (void)nl_local_2;
    const size_t nl_local_3 = ((size_t)UINTMAX_C(25));
    (void)nl_local_3;
    const size_t nl_local_4 = ((size_t)UINTMAX_C(7));
    (void)nl_local_4;
    const size_t nl_binary_20 = nl_local_3 - nl_local_4;
    const size_t nl_local_5 = nl_binary_20;
    (void)nl_local_5;
    const size_t nl_binary_25 = nl_local_2 - nl_local_5;
    const size_t nl_local_6 = nl_binary_25;
    (void)nl_local_6;
    size_t nl_loop_value_29;
    size_t nl_loop_carry_29 = ((size_t)UINTMAX_C(3));
    for (;;) {
        const size_t nl_local_7 = nl_loop_carry_29;
        if (review_phases >= 5 || nl_local_7 != review_expected[review_phases]) abort();
        ++review_phases;
        (void)nl_local_7;
        const _Bool nl_binary_4 = nl_local_7 < ((size_t)UINTMAX_C(15));
        if (nl_binary_4) {
            const size_t nl_binary_4 = nl_local_7 + ((size_t)UINTMAX_C(3));
            const size_t nl_loop_next_5_0 = nl_binary_4;
            nl_loop_carry_29 = nl_loop_next_5_0;
            continue;
        } else {
            nl_loop_value_29 = nl_local_7;
            break;
        }
    }
    const size_t nl_local_7 = nl_loop_value_29;
    (void)nl_local_7;
    const size_t nl_local_8 = nl_local_7;
    (void)nl_local_8;
    if (nl_local_6 != 18 || nl_local_8 != 15) abort();
    const _Bool nl_binary_37 = nl_local_6 < nl_local_8;
    const _Bool nl_local_9 = nl_binary_37;
    (void)nl_local_9;
    uint8_t nl_if_value_1_41;
    if (nl_local_9) {
        selected_arm = 1;
        ++seen_exits;
        return;
    } else {
        selected_arm = 2;
        const uint8_t nl_local_10 = nl_local_1.f1;
        (void)nl_local_10;
        uint8_t nl_loan_result_5;
        {
            uint8_t *const nl_local_11 = &nl_local_1.f0;
            (void)nl_local_11;
            const uint8_t nl_incoming_7 = nl_local_10;
            const uint8_t nl_replace_old_7 = *nl_local_11;
            if (nl_local_11 != &nl_local_1.f0 || !((seen_changes == 0 && *nl_local_11 == 67 && nl_incoming_7 == 203) || (seen_changes == 1 && *nl_local_11 == 203 && nl_incoming_7 == 203))) abort();
            ++seen_changes;
            *nl_local_11 = nl_incoming_7;
            nl_loan_result_5 = nl_replace_old_7;
        }
        (void)nl_loan_result_5;
        uint8_t nl_loan_result_11;
        {
            uint8_t *const nl_local_12 = &nl_local_1.f0;
            (void)nl_local_12;
            const uint8_t nl_incoming_13 = nl_local_10;
            const uint8_t nl_replace_old_13 = *nl_local_12;
            if (nl_local_12 != &nl_local_1.f0 || !((seen_changes == 0 && *nl_local_12 == 67 && nl_incoming_13 == 203) || (seen_changes == 1 && *nl_local_12 == 203 && nl_incoming_13 == 203))) abort();
            ++seen_changes;
            *nl_local_12 = nl_incoming_13;
            nl_loan_result_11 = nl_replace_old_13;
        }
        nl_if_value_1_41 = nl_loan_result_11;
    }
    const uint8_t nl_local_13 = nl_if_value_1_41;
    (void)nl_local_13;
    const uint8_t nl_local_14 = nl_local_1.f0;
    (void)nl_local_14;
    const uint8_t nl_local_15 = nl_local_1.f1;
    (void)nl_local_15;
    const uint8_t nl_local_16 = nl_local_13;
    (void)nl_local_16;
    if (nl_local_8 != 15) abort();
    if (nl_local_6 != 18) abort();
    if (nl_local_9 != 0) abort();
    if (nl_local_16 != 203) abort();
    if (nl_local_13 != 203) abort();
    if (nl_local_14 != 203) abort();
    if (nl_local_15 != 203) abort();
    if (selected_arm != 2) abort();
    return;
}

int main(void)
{
    nl_fn_10();
    if (review_phases != 5) abort();
    if (seen_changes != 2 || seen_exits != 0) abort();
    return 0;
}
