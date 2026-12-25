#include <stdint.h>
#include <stdlib.h>
unsigned long adler32(unsigned long adler, const unsigned char *buf, unsigned len);
int main(void)
{
    uint8_t *t = malloc(40 ? 40 : 1);
    if (!t) return 2;
    for (unsigned i = 0; i < 40; i++) t[i] = (uint8_t)(7 * i + 3);
    unsigned long r = adler32(1, t, 40);
    free(t);
    return r != 659493581ul;
}
