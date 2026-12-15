#include <stdio.h>
#define NL_SCALAR_PHASE(v) printf("phase %zu\n", (v))
#define NL_SCALAR_RESULT(v) printf("exit %zu\n", (v))
/* North Star V0/V1/AVS Checked-C reference output. */
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

#ifdef NEWLANG_SCALAR_LOOP_OBSERVER
#include NEWLANG_SCALAR_LOOP_OBSERVER
#endif
#ifndef NL_SCALAR_PHASE
#define NL_SCALAR_PHASE(...) ((void)0)
#endif
#ifndef NL_SCALAR_RESULT
#define NL_SCALAR_RESULT(...) ((void)0)
#endif

static void nl_fn_10(void);

static void nl_fn_10(void)
{
    size_t nl_local_1;
    size_t nl_loop_carry_3 = (size_t)UINTMAX_C(1);
    for (;;) {
        const size_t nl_loop_phase_3 = nl_loop_carry_3;
        NL_SCALAR_PHASE(nl_loop_phase_3);
        if (nl_loop_phase_3 < (size_t)UINTMAX_C(4)) {
            nl_loop_carry_3 = nl_loop_phase_3 + (size_t)UINTMAX_C(1);
            continue;
        }
        nl_local_1 = nl_loop_phase_3;
        NL_SCALAR_RESULT(nl_local_1);
        break;
    }
    (void)nl_local_1;
    (void)nl_local_1;
    (void)0;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
