#define main track_r_original_entry
#include "original.c"
#undef main

#include <stdio.h>

int main(void)
{
    const unsigned int east = nl_fn_13();
    const unsigned int west = nl_fn_14();
    const unsigned int reversed = nl_fn_18(228, 34);
    const unsigned int first = nl_fn_10(31, 207);
    const unsigned int second = nl_fn_11(31, 207);

    if (printf("observe_east=%u\nobserve_west=%u\nreverse_select=%u\nkeep_first=%u\nkeep_second=%u\n",
               east, west, reversed, first, second) < 0) {
        return 30;
    }
    return east == 167 && west == 79 && reversed == 228 && first == 31 && second == 207 ? 0 : 31;
}
