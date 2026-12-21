#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdlib.h>
#include <stddef.h>
typedef struct { uint8_t tag; union { uint8_t variant_1; }; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 2 && _Alignof(nl_type_10) == 1 && offsetof(nl_type_10, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_10, variant_1) == 1 && sizeof(uint8_t) == 1 && _Alignof(uint8_t) == 1, "NewLang payload target layout");
static void nl_fn_10(void);

static void nl_fn_10(void)
{
    nl_type_10 nl_result_3 = {.tag = 1, .variant_1 = 5};
    nl_type_10 nl_local_1 = nl_result_3;
    (void)nl_local_1;
    nl_type_10 nl_loan_result_6;
    {
        nl_type_10 *const nl_local_2 = &nl_local_1;
        (void)nl_local_2;
        nl_type_10 nl_result_10 = {.tag = 2};
        const nl_type_10 nl_incoming_8 = nl_result_10;
        const nl_type_10 nl_replace_old_8 = *nl_local_2;
        *nl_local_2 = nl_incoming_8;
        nl_loan_result_6 = nl_replace_old_8;
    }
    const nl_type_10 nl_local_3 = nl_loan_result_6;
    (void)nl_local_3;
    (void)nl_local_3;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
