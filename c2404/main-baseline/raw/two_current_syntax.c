#include <stdint.h>

#include <limits.h>
_Static_assert(CHAR_BIT == 8, "NewLang C17 requires 8-bit bytes");
_Static_assert(UINT8_MAX == 255 && sizeof(uint8_t) == 1 && ((uint8_t)-1) == 255, "NewLang C17 requires exact 8-bit uint8_t");
#include <stdlib.h>
#include <stddef.h>
typedef struct { void *address; } nl_grant_box;
typedef struct { nl_grant_box *f0, *f1; } nl_grant_bundle;
/* Preserve actual allocator outcomes through host optimization. */
static void *(*volatile nl_allocate_one)(size_t) = malloc;
static void (*volatile nl_release_one)(void *) = free;
typedef struct { uint8_t f0; } nl_type_10;
_Static_assert(sizeof(nl_type_10) == 1 && _Alignof(nl_type_10) == 1, "NewLang nominal target layout");
_Static_assert(offsetof(nl_type_10, f0) == 0, "NewLang nominal field layout");
static void nl_fn_11(void);
static void nl_fn_10(void);

static void nl_fn_11(void)
{
    _Static_assert(sizeof(nl_type_10) == 1 && _Alignof(nl_type_10) == 1 && _Alignof(max_align_t) >= 1, "grant layout");
    nl_grant_box nl_grant_3 = {nl_allocate_one(sizeof(nl_type_10))};
    if (!nl_grant_3.address) {
    } else {
        const nl_grant_bundle nl_local_1 = {&nl_grant_3, &nl_grant_3};
        (void)nl_local_1;
        const nl_grant_bundle nl_pattern_4 = nl_local_1;
        nl_grant_box *const nl_local_2 = nl_pattern_4.f0;
        (void)nl_local_2;
        nl_grant_box *const nl_local_3 = nl_pattern_4.f1;
        (void)nl_local_3;
        nl_grant_box *const nl_local_4 = nl_local_2;
        (void)nl_local_4;
        nl_grant_box *const nl_local_5 = nl_local_3;
        (void)nl_local_5;
        _Static_assert(sizeof(nl_type_10) == 1 && _Alignof(nl_type_10) == 1 && _Alignof(max_align_t) >= 1, "grant layout");
        nl_grant_box nl_grant_14 = {nl_allocate_one(sizeof(nl_type_10))};
        if (!nl_grant_14.address) {
            nl_release_one(nl_local_4->address);
            nl_local_4->address = NULL;
        } else {
            const nl_grant_bundle nl_local_6 = {&nl_grant_14, &nl_grant_14};
            (void)nl_local_6;
            const nl_grant_bundle nl_pattern_4 = nl_local_6;
            nl_grant_box *const nl_local_7 = nl_pattern_4.f0;
            (void)nl_local_7;
            nl_grant_box *const nl_local_8 = nl_pattern_4.f1;
            (void)nl_local_8;
            nl_release_one(nl_local_7->address);
            nl_local_7->address = NULL;
            nl_release_one(nl_local_4->address);
            nl_local_4->address = NULL;
        }
    }
    return;
}

static void nl_fn_10(void)
{
    nl_fn_11();
    return;
}

int main(void)
{
    nl_fn_10();
    return 0;
}
