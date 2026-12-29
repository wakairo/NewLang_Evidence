#include "lib.h"
#include "foreign.h"
#include <stdio.h>

uint8_t measured_length(const uint8_t *s, size_t s_len)
{
    return s_len && s[0] == 0 ? (uint8_t)s_len : 0;
}

int main(void)
{
    printf("result=%u ", (unsigned)exercise());
    return 0;
}
