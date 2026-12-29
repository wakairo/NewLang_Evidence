#include "foreign.h"
#include "lib.h"

#include <stdio.h>

void fill(uint8_t *buf, size_t count)
{
    if (count != 0)
        buf[0] = 7;
}

int main(void)
{
    printf("V%u\n", (unsigned)observe());
    return 0;
}
