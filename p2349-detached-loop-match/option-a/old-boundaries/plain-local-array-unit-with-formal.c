#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdio.h>
#include <stdlib.h>
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

_Static_assert(sizeof(size_t) == 8, "NewLang usize target size");
_Static_assert(_Alignof(size_t) == 8, "NewLang usize target alignment");

#include <stddef.h>
typedef struct { uint8_t elements[1]; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 1 && _Alignof(nl_type_10) == 1, "NewLang Array target layout");
typedef struct { const uint8_t *data; size_t length; } nl_read_span_type_10;
typedef struct { uint8_t *data; size_t length; } nl_write_span_type_10;
static void nl_fn_11(const size_t nl_local_1);
static void nl_fn_10(void);

static void nl_fn_11(const size_t nl_local_1)
{
    (void)nl_local_1;
    const uint8_t nl_element_3 = 57;
    const nl_type_10 nl_array_2 = { .elements = { nl_element_3, } };
    const nl_type_10 nl_local_2 = nl_array_2;
    (void)nl_local_2;
    const _Bool nl_binary_8 = nl_local_1 == ((size_t)UINTMAX_C(39));
    if (!(nl_binary_8)) {
        fputs("NewLang: assertion failed\n", stderr);
        abort();
    }
    return;
}

static void nl_fn_10(void)
{
    const size_t nl_actual_2_0 = ((size_t)UINTMAX_C(39));
    nl_fn_11(nl_actual_2_0);
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
