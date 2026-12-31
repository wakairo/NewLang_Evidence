#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include "library.h"

int main(int argc, char **argv)
{
    if (argc != 2)
        return 2;
    const uint8_t argument = argv[1][0] == '1' ? 1 : 7;
    printf("R%u\n", (unsigned)pick(argument));
    return 0;
}
