#include <stdio.h>
#define main pank_emitted_main
#include "emitted.c"
#undef main

int main(void)
{
    const size_t quotient = nl_fn_10(29, 6);
    const size_t no_lanes = nl_fn_10(29, 0);
    const size_t no_volume = nl_fn_10(0, 6);
    const unsigned observer = nl_fn_12();
    const int unit_entry = pank_emitted_main();
    printf("lane-share=%zu,%zu,%zu observer=%u unit-entry=%d\n",
           quotient, no_lanes, no_volume, observer, unit_entry);
    return (quotient == 4 && no_lanes == 0 && no_volume == 0
            && observer == 0 && unit_entry == 0) ? 0 : 1;
}
