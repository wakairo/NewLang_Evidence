#include "five-runtime-selections.h"
#include <stdio.h>
int main(int argc, char **argv)
{
    if (argc != 2)
        return 2;
    const char *const v = argv[1];
    printf("R%u", (unsigned)select_five(v[0] == '1' ? 1 : 7,
                                       v[1] == '1' ? 1 : 7,
                                       v[2] == '1' ? 1 : 7,
                                       v[3] == '1' ? 1 : 7,
                                       v[4] == '1' ? 1 : 7));
    return 0;
}
