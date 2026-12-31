#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

int main(int argc, char **argv)
{
    if (argc != 2)
        return 2;
    const uint8_t i = (uint8_t)strtoul(argv[1], NULL, 10);
    printf("V%u\n", (unsigned int)pick(i));
    return 0;
}
