static unsigned steps;
#include <stdlib.h>
static unsigned observer_phase,observer_changes,observer_arm=99;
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
    const uint8_t nl_member_4 = 43;
    const uint8_t nl_member_6 = 219;
    const nl_type_10 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_6, };
    nl_type_10 nl_local_1 = nl_product_2;
    const volatile uint8_t *const observer_0 = &nl_local_1.f0;
    const volatile uint8_t *const observer_1 = &nl_local_1.f1;
    if (*observer_0 != 43 || *observer_1 != 219) exit(91);
    observer_phase=1;
    (void)nl_local_1;
    const size_t nl_local_2 = ((size_t)UINTMAX_C(120));
    (void)nl_local_2;
    const size_t nl_local_3 = ((size_t)UINTMAX_C(91));
    (void)nl_local_3;
    const size_t nl_binary_17 = nl_local_2 - nl_local_3;
    const size_t nl_local_4 = nl_binary_17;
    (void)nl_local_4;
    const size_t nl_local_5 = ((size_t)UINTMAX_C(28));
    (void)nl_local_5;
    const _Bool nl_binary_25 = nl_local_5 < nl_local_4;
    uint8_t nl_if_value_1_26;
    if (nl_binary_25) {
        observer_arm=0;
        uint8_t nl_loan_result_2;
        {
            uint8_t *const nl_local_6 = &nl_local_1.f0;
            if (nl_local_6 != observer_0 || *observer_0 != 43 || *observer_1 != 219) exit(91);
            const uint8_t nl_incoming_4 = 173;
            const uint8_t nl_replace_old_4 = *nl_local_6;
            if (nl_replace_old_4 != 43) exit(91);
            *nl_local_6 = nl_incoming_4;
            ++observer_changes;
            if (*observer_0 != 173 || *observer_1 != 219) exit(91);
            nl_loan_result_2 = nl_replace_old_4;
        }
        nl_if_value_1_26 = nl_loan_result_2;
    } else {
        observer_arm=1;
        {
            const uint8_t nl_local_6 = nl_local_1.f1;
    if (nl_local_6 != 219) exit(92);
    steps += 2;
            (void)nl_local_6;
            (void)nl_local_6;
            {
                if (observer_phase != 1 || observer_arm != 1 || *observer_0 != 43 || *observer_1 != 219) exit(91);
        observer_phase=2;
        return;
            }
        }
    }
    if (observer_phase != 1 || observer_arm != 0 || *observer_0 != 173 || *observer_1 != 219) exit(91);
    observer_phase=3;
    const uint8_t nl_local_7 = nl_if_value_1_26;
    if (nl_local_7 != 43 || observer_phase != 3) exit(91);
    (void)nl_local_7;
    const uint8_t nl_local_8 = nl_local_1.f0;
    if (nl_local_8 != 173 || observer_phase != 3) exit(91);
    (void)nl_local_8;
    const uint8_t nl_local_9 = nl_local_1.f1;
    if (nl_local_9 != 219 || observer_phase != 3) exit(91);
    observer_phase=4;
    (void)nl_local_9;
    const uint8_t nl_local_10 = nl_local_7;
    if (nl_local_10 != 43) exit(92);
    steps += 3;
    (void)nl_local_10;
    (void)nl_local_10;
    (void)nl_local_8;
    (void)nl_local_9;
    return;
}

int main(void)
{
    nl_fn_10();
    if (steps != 3) exit(93);
    if (observer_phase != 4 || observer_arm != 0 || observer_changes != 1) exit(91);
    return 0;
}
