#define main track_r_original_entry
#include "original.c"
#undef main

#include <stdio.h>

int main(void)
{
    const size_t observation = nl_fn_14();
    const size_t selected = nl_fn_11(12, (size_t)40961);

    if (printf("wide_observation=%zu\nselect_wide=%zu\n", observation, selected) < 0) {
        return 30;
    }
    return observation == (size_t)30107 && selected == (size_t)40961 ? 0 : 31;
}
