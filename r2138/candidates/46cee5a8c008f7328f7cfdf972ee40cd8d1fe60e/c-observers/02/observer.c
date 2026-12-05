#define main track_r_original_entry
#include "original.c"
#undef main

#include <stdio.h>

int main(void)
{
    const unsigned int passed = nl_fn_11(43);
    const unsigned int repeated = nl_fn_12(218);

    if (printf("pass_sample=%u\nrepeat_sample=%u\n", passed, repeated) < 0) {
        return 30;
    }
    return passed == 43 && repeated == 218 ? 0 : 31;
}
