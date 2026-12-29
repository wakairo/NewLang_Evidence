#if defined(__GNUC__) && !defined(__clang__) && (__GNUC__ < 14 || (__GNUC__ == 14 && __GNUC_MINOR__ < 2))
#error "NewLang C17 requires GCC 14.2 or later, or Clang; older GCC can miscompile valid C (PR114207)"
#endif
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
typedef struct { uintptr_t f0, f1; } nl_grant_bundle;
/* Preserve actual allocator outcomes through host optimization. */
static void *(*volatile nl_allocate_one)(size_t) = malloc;
static void (*volatile nl_release_one)(void *) = free;
typedef struct { uint32_t f0; } nl_type_11;
_Static_assert(sizeof(nl_type_11) == 4 && _Alignof(nl_type_11) == 4, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_11, f0) == 0, "NewLang nominal field layout");
typedef struct { uint8_t f0; size_t f1; } nl_type_12;
_Static_assert(sizeof(nl_type_12) == 16 && _Alignof(nl_type_12) == 8, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_12, f0) == 0, "NewLang nominal field layout");
_Static_assert(offsetof(nl_type_12, f1) == 8, "NewLang nominal field layout");
static void nl_fn_10(void);

static void nl_fn_10(void)
{
    _Static_assert(sizeof(nl_type_11) == 4 && _Alignof(nl_type_11) == 4 && _Alignof(max_align_t) >= 4, "grant layout");
    const uintptr_t nl_grant_3 = (uintptr_t)nl_allocate_one(sizeof(nl_type_11));
    if (!nl_grant_3) {
    } else {
        const nl_grant_bundle nl_local_1 = {nl_grant_3, nl_grant_3};
        (void)nl_local_1;
        const nl_grant_bundle nl_pattern_4 = nl_local_1;
        const uintptr_t nl_local_2 = nl_pattern_4.f0;
        (void)nl_local_2;
        const uintptr_t nl_local_3 = nl_pattern_4.f1;
        (void)nl_local_3;
        const uint8_t nl_member_9 = 0;
        const size_t nl_member_11 = ((size_t)UINTMAX_C(0));
        const nl_type_12 nl_product_7 = { .f0 = nl_member_9, .f1 = nl_member_11, };
        const nl_type_12 nl_local_4 = nl_product_7;
        (void)nl_local_4;
        nl_type_12 nl_loop_value_16;
        nl_type_12 nl_loop_carry_16 = nl_local_4;
        size_t nl_loop_carry_16_1 = ((size_t)UINTMAX_C(0));
        for (;;) {
            const nl_type_12 nl_local_5 = nl_loop_carry_16;
            (void)nl_local_5;
            const size_t nl_local_6 = nl_loop_carry_16_1;
            (void)nl_local_6;
            const nl_type_12 nl_pattern_3 = nl_local_5;
            const uint8_t nl_local_7 = nl_pattern_3.f0;
            (void)nl_local_7;
            const size_t nl_local_8 = nl_pattern_3.f1;
            (void)nl_local_8;
            const _Bool nl_binary_8 = nl_local_6 < ((size_t)UINTMAX_C(3));
            if (nl_binary_8) {
                const uint8_t nl_member_4 = nl_local_7;
                const size_t nl_int_7_0 = nl_local_6;
                const size_t nl_int_7_1 = ((size_t)UINTMAX_C(1));
                const size_t nl_binary_7 = (size_t)((uintmax_t)nl_int_7_0 + (uintmax_t)nl_int_7_1);
                const size_t nl_member_8 = nl_binary_7;
                const nl_type_12 nl_product_2 = { .f0 = nl_member_4, .f1 = nl_member_8, };
                const nl_type_12 nl_loop_next_12_0 = nl_product_2;
                const size_t nl_int_11_0 = nl_local_6;
                const size_t nl_int_11_1 = ((size_t)UINTMAX_C(1));
                const size_t nl_binary_11 = (size_t)((uintmax_t)nl_int_11_0 + (uintmax_t)nl_int_11_1);
                const size_t nl_loop_next_12_1 = nl_binary_11;
                nl_loop_carry_16 = nl_loop_next_12_0;
                nl_loop_carry_16_1 = nl_loop_next_12_1;
                continue;
            } else {
                {
                    const uintptr_t *const nl_local_9 = &nl_local_3;
                    (void)nl_local_9;
                    const uintptr_t *const nl_actual_8_0 = nl_local_9;
                    const size_t nl_actual_8_1 = ((size_t)UINTMAX_C(0));
                    const uint8_t nl_actual_8_2 = (uint8_t)7;
                    ((unsigned char *)*nl_actual_8_0)[nl_actual_8_1] = nl_actual_8_2;
                }
                const uint8_t nl_member_14 = nl_local_7;
                const size_t nl_member_16 = nl_local_8;
                const nl_type_12 nl_product_12 = { .f0 = nl_member_14, .f1 = nl_member_16, };
                nl_loop_value_16 = nl_product_12;
                break;
            }
        }
        const nl_type_12 nl_local_5 = nl_loop_value_16;
        (void)nl_local_5;
        {
            const uintptr_t *const nl_local_6 = &nl_local_3;
            (void)nl_local_6;
            const uintptr_t *const nl_actual_23_0 = nl_local_6;
            const size_t nl_actual_23_1 = ((size_t)UINTMAX_C(0));
            const uint8_t nl_raw_byte_23 = ((const unsigned char *)*nl_actual_23_0)[nl_actual_23_1];
            (void)nl_raw_byte_23;
            const uint8_t nl_local_7 = nl_raw_byte_23;
            (void)nl_local_7;
            const uint8_t nl_local_8 = (uint8_t)nl_local_7;
            (void)nl_local_8;
            const uint8_t nl_int_32_0 = nl_local_8;
            const uint8_t nl_int_32_1 = 7;
            const _Bool nl_binary_32 = (_Bool)((uintmax_t)nl_int_32_0 == (uintmax_t)nl_int_32_1);
            if (!(nl_binary_32)) {
                fputs("NewLang: assertion failed\n", stderr);
                abort();
            }
        }
        nl_release_one((void *)nl_local_2);
        const nl_type_12 nl_pattern_42 = nl_local_5;
        const uint8_t nl_local_9 = nl_pattern_42.f0;
        (void)nl_local_9;
        const size_t nl_local_10 = nl_pattern_42.f1;
        (void)nl_local_10;
        const _Bool nl_binary_47 = nl_local_10 == ((size_t)UINTMAX_C(3));
        if (!(nl_binary_47)) {
            fputs("NewLang: assertion failed\n", stderr);
            abort();
        }
    }
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
