#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
typedef struct { uint8_t tag; uint8_t ok; uint8_t err; } nl_type_10;
static void nl_fn_10(void);

static void nl_fn_10(void)
{
    nl_type_10 nl_result_3 = {.tag = 1, .ok = 37};
    const nl_type_10 nl_local_1 = nl_result_3;
    (void)nl_local_1;
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
