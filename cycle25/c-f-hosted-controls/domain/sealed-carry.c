#if defined(__GNUC__) && !defined(__clang__) && (__GNUC__ < 14 || (__GNUC__ == 14 && __GNUC_MINOR__ < 2))
#error "NewLang C17 requires GCC 14.2 or later, or Clang; older GCC can miscompile valid C (PR114207)"
#endif
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdlib.h>
#include <stddef.h>
typedef struct { uint8_t tag; union { uint8_t variant_2; }; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 2 && _Alignof(nl_type_10) == 1 && offsetof(nl_type_10, tag) == 0, "NewLang closed sum target layout");
_Static_assert(offsetof(nl_type_10, variant_2) == 1 && sizeof(uint8_t) == 1 && _Alignof(uint8_t) == 1, "NewLang payload target layout");
static void nl_fn_10_1(const nl_type_10 nl_local_3);
static void nl_fn_11(void);

static void nl_fn_10_1(const nl_type_10 nl_local_3)
{
    (void)nl_local_3;
    const nl_type_10 nl_matched_1_3 = nl_local_3;
    switch (nl_matched_1_3.tag) {
    case 2: {
        const uint8_t nl_local_4 = nl_matched_1_3.variant_2;
        (void)nl_local_4;
        break;
    }
    default: abort();
    }
    return;
}

static void nl_fn_11(void)
{
    nl_type_10 nl_result_3 = {.tag = 2, .variant_2 = 0};
    const nl_type_10 nl_local_1 = nl_result_3;
    (void)nl_local_1;
    nl_type_10 nl_loop_value_8;
    nl_type_10 nl_loop_carry_8 = nl_local_1;
    _Bool nl_loop_carry_8_1 = ((_Bool)1);
    for (;;) {
        const nl_type_10 nl_local_2 = nl_loop_carry_8;
        (void)nl_local_2;
        const _Bool nl_local_3 = nl_loop_carry_8_1;
        (void)nl_local_3;
        if (nl_local_3) {
            const nl_type_10 nl_loop_next_4_0 = nl_local_2;
            const _Bool nl_loop_next_4_1 = ((_Bool)0);
            nl_loop_carry_8 = nl_loop_next_4_0;
            nl_loop_carry_8_1 = nl_loop_next_4_1;
            continue;
        } else {
            nl_loop_value_8 = nl_local_2;
            break;
        }
    }
    const nl_type_10 nl_local_2 = nl_loop_value_8;
    (void)nl_local_2;
    const nl_type_10 nl_actual_11_0 = nl_local_2;
    nl_fn_10_1(nl_actual_11_0);
    return;
}

int main(void)
{
    nl_fn_11();
    return 0;
}
