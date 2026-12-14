#include <stdio.h>
#define main pank_emitted_main
#include "emitted.c"
#undef main

int main(void)
{
    const unsigned on_register = nl_fn_12(1, 37);
    const unsigned substitute = nl_fn_12(1, 19);
    const unsigned bypass = nl_fn_12(0, 19);
    const unsigned observer = nl_fn_11();
    const int unit_entry = pank_emitted_main();
    printf("route=%u,%u,%u observer=%u unit-entry=%d\n",
           on_register, substitute, bypass, observer, unit_entry);
    return (on_register == 37 && substitute == 61 && bypass == 19
            && observer == 0 && unit_entry == 0) ? 0 : 1;
}
