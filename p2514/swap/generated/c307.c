/* Generated from c307.nl. Change that file, not this one.
 * newlangc 0.1.0 (P0 bootstrap), sources sha256:cd890b23cc2bae621e33685e69e72c13b61344258914416d76f04501a44dc4de
 * --emit-c-library --contracts=check */
#include "c307.h"

#if defined(__GNUC__) && !defined(__clang__) && (__GNUC__ < 14 || (__GNUC__ == 14 && __GNUC_MINOR__ < 2))
#error "NewLang C17 requires GCC 14.2 or later, or Clang; older GCC can miscompile valid C (PR114207)"
#endif
#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stddef.h>
_Static_assert(SIZE_MAX == UINTMAX_C(18446744073709551615), "NewLang usize target mismatch");

_Static_assert(sizeof(size_t) == 8, "NewLang usize target size");
_Static_assert(_Alignof(size_t) == 8, "NewLang usize target alignment");

#include <stddef.h>
typedef struct { int16_t elements[675]; } nl_type_13;
_Static_assert(sizeof(nl_type_13) == 1350 && _Alignof(nl_type_13) == 2, "NewLang Array target layout");
typedef struct { const int16_t *data; size_t length; } nl_read_span_type_12;
typedef struct { int16_t *data; size_t length; } nl_write_span_type_12;
static _Bool nl_fn_10(const nl_type_13 *const nl_local_4, const size_t nl_local_5, const uint64_t nl_local_6);

static _Bool nl_fn_10(const nl_type_13 *const nl_local_4, const size_t nl_local_5, const uint64_t nl_local_6)
{
    (void)nl_local_4;
    (void)nl_local_5;
    (void)nl_local_6;
    const _Bool nl_binary_4 = nl_local_5 >= ((size_t)UINTMAX_C(668));
    if (nl_binary_4) {
        return ((_Bool)1);
    } else {
    }
    const size_t nl_int_11_0 = nl_local_5;
    const size_t nl_int_11_1 = ((size_t)UINTMAX_C(8));
    const size_t nl_binary_11 = (size_t)((uintmax_t)nl_int_11_0 + (uintmax_t)nl_int_11_1);
    const size_t nl_local_7 = nl_binary_11;
    (void)nl_local_7;
    const _Bool nl_binary_16 = ((size_t)UINTMAX_C(668)) <= nl_local_7;
    if (nl_binary_16) {
        return ((_Bool)1);
    } else {
    }
    const nl_type_13 *const nl_actual_22_0 = nl_local_4;
    const nl_read_span_type_12 nl_span_22 = { nl_actual_22_0->elements, 675 };
    (void)nl_span_22;
    const nl_read_span_type_12 nl_actual_26_0 = nl_span_22;
    const size_t nl_int_25_0 = nl_local_5;
    const size_t nl_int_25_1 = ((size_t)UINTMAX_C(8));
    const size_t nl_binary_25 = (size_t)((uintmax_t)nl_int_25_0 + (uintmax_t)nl_int_25_1);
    const size_t nl_actual_26_1 = nl_binary_25;
    const int16_t *const nl_span_26 = nl_actual_26_0.data + nl_actual_26_1;
    (void)nl_span_26;
    const int16_t nl_read_27 = *nl_span_26;
    const int32_t nl_local_8 = (int32_t)nl_read_27;
    (void)nl_local_8;
    const int32_t nl_int_33_0 = nl_local_8;
    const int32_t nl_int_33_1 = nl_local_8;
    const uintmax_t nl_bits_33 = ((uintmax_t)nl_int_33_0 * (uintmax_t)nl_int_33_1) & UINTMAX_C(4294967295);
    const int32_t nl_binary_33 = (int32_t)(nl_bits_33 <= UINTMAX_C(2147483647) ? (intmax_t)nl_bits_33 : -INTMAX_C(1) - (intmax_t)(UINTMAX_C(4294967295) ^ nl_bits_33));
    const int32_t nl_local_9 = nl_binary_33;
    (void)nl_local_9;
    const int32_t nl_int_38_0 = nl_local_9;
    const int32_t nl_int_38_1 = ((int32_t)UINTMAX_C(0));
    const _Bool nl_binary_38 = (_Bool)((intmax_t)nl_int_38_0 < (intmax_t)nl_int_38_1);
    if (nl_binary_38) {
        return ((_Bool)0);
    } else {
    }
    const uint64_t nl_int_46_0 = (uint64_t)nl_local_9;
    const uint64_t nl_int_46_1 = nl_local_6;
    const _Bool nl_binary_46 = (_Bool)((uintmax_t)nl_int_46_0 > (uintmax_t)nl_int_46_1);
    return nl_binary_46;
}

#include <stdio.h>
#include <stdlib.h>

static _Noreturn void nl_refuse(const char *function, const char *argument,
                                const char *reason)
{
    fprintf(stderr, "NewLang: %s: %s: %s\n", function, argument, reason);
    abort();
}
static inline uintptr_t nl_range_end(const char *function, const char *argument,
                                     const void *start, size_t count, size_t size,
                                     size_t alignment)
{
    const uintptr_t first = (uintptr_t)start;
    if (count > PTRDIFF_MAX / size)
        nl_refuse(function, argument, "2: the range is larger than PTRDIFF_MAX bytes");
    if (count * size > UINTPTR_MAX - first)
        nl_refuse(function, argument, "3: the range passes the last address");
    if (count && first % alignment)
        nl_refuse(function, argument, "5: the address does not suit the type");
    return first + count * size;
}

bool past_root(const int16_t *nl_a0, size_t nl_a1, uint64_t nl_a2)
{
    if (!nl_a0)
        nl_refuse("past_root", "primes", "1: the pointer is NULL");
    (void)nl_range_end("past_root", "primes", nl_a0, 675, sizeof(int16_t), _Alignof(int16_t));
    return nl_fn_10((const nl_type_13 *)nl_a0, nl_a1, nl_a2);
}
