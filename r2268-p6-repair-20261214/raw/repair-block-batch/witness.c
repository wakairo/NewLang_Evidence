#include <stdio.h>
#define main pank_emitted_main
#include "emitted.c"
#undef main

int main(void)
{
    const size_t quotient = nl_fn_12(43, 8, 1);
    const size_t remainder = nl_fn_12(43, 8, 0);
    const size_t zero_width = nl_fn_12(43, 0, 0);
    const unsigned observer = nl_fn_11();
    const int unit_entry = pank_emitted_main();
    printf("block=%zu,%zu,%zu observer=%u unit-entry=%d\n",
           quotient, remainder, zero_width, observer, unit_entry);
    return (quotient == 5 && remainder == 3 && zero_width == 0
            && observer == 0 && unit_entry == 0) ? 0 : 1;
}
