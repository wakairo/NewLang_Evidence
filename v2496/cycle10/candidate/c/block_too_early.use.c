#include <stdint.h>
#include <stdlib.h>
unsigned long adler32(unsigned long adler, const unsigned char *buf, unsigned len);
int main(void)
{
    uint8_t *t = malloc(31 ? 31 : 1);
    if (!t) return 2;
    for (unsigned i = 0; i < 31; i++) t[i] = (uint8_t)(7 * i + 3);
    unsigned long r = adler32(1, t, 31);
    free(t);
    return r != 2374962453ul;
}
