#if defined(__GNUC__) && !defined(__clang__) && (__GNUC__ < 14 || (__GNUC__ == 14 && __GNUC_MINOR__ < 2))
#error "NewLang C17 requires GCC 14.2 or later, or Clang; older GCC can miscompile valid C (PR114207)"
#endif
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
typedef struct { uint8_t f0; uint8_t f1; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 2 && _Alignof(nl_type_10) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_10, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_10, f1) == 1, "NewLang nominal field layout");
static void nl_fn_10(void);

static void nl_fn_10(void)
{
    const uint8_t nl_member_4 = 31;
    const uint8_t nl_member_6 = 7;
    const nl_type_10 nl_product_2 = { .f1 = nl_member_4, .f0 = nl_member_6, };
    nl_type_10 nl_local_1 = nl_product_2;
    (void)nl_local_1;
    const uint8_t nl_local_2 = nl_local_1.f0;
    (void)nl_local_2;
    uint8_t nl_loan_result_12;
    {
        uint8_t *const nl_local_3 = &nl_local_1.f1;
        (void)nl_local_3;
        const uint8_t nl_incoming_14 = nl_local_2;
        const uint8_t nl_replace_old_14 = *nl_local_3;
        *nl_local_3 = nl_incoming_14;
        nl_loan_result_12 = nl_replace_old_14;
    }
    const uint8_t nl_local_4 = nl_loan_result_12;
    (void)nl_local_4;
    uint8_t nl_loan_result_19;
    {
        uint8_t *const nl_local_5 = &nl_local_1.f0;
        (void)nl_local_5;
        const uint8_t nl_incoming_21 = nl_local_4;
        const uint8_t nl_replace_old_21 = *nl_local_5;
        *nl_local_5 = nl_incoming_21;
        nl_loan_result_19 = nl_replace_old_21;
    }
    const uint8_t nl_local_6 = nl_loan_result_19;
    (void)nl_local_6;
    const uint8_t nl_local_7 = nl_local_1.f0;
    (void)nl_local_7;
    const uint8_t nl_local_8 = nl_local_1.f1;
    (void)nl_local_8;
    (void)nl_local_2;
    (void)nl_local_4;
    (void)nl_local_6;
    (void)nl_local_7;
    (void)nl_local_8;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
