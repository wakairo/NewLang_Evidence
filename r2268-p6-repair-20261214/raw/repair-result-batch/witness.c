#include <stdio.h>
#define main pank_emitted_main
#include "emitted.c"
#undef main

int main(void)
{
    const nl_type_10 present = {.tag = 1, .ok = 11};
    const nl_type_10 unusable = {.tag = 1, .ok = 0};
    const nl_type_10 rejected = {.tag = 2, .err = 71};
    const size_t quotient = nl_fn_12(54, present, 1);
    const size_t remainder = nl_fn_12(54, present, 0);
    const size_t empty = nl_fn_12(54, unusable, 0);
    const size_t reason = nl_fn_12(54, rejected, 1);
    const unsigned observer = nl_fn_11();
    const int unit_entry = pank_emitted_main();
    printf("result=%zu,%zu,%zu,%zu observer=%u unit-entry=%d\n",
           quotient, remainder, empty, reason, observer, unit_entry);
    return (quotient == 4 && remainder == 10 && empty == 0 && reason == 71
            && observer == 0 && unit_entry == 0) ? 0 : 1;
}
