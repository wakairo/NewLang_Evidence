#include <stdint.h>
#include <stdlib.h>
unsigned long adler32(unsigned long adler, const unsigned char *buf, unsigned len);
int main(void)
{
    uint8_t *t = malloc(1);
    if (!t) return 2;
    unsigned long r = adler32(1, t + 1, 0);
    free(t);
    return r != 1;
}
