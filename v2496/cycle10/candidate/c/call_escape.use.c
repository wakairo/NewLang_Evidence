#include <stdint.h>
#include <stdlib.h>
unsigned long adler32(unsigned long adler, const unsigned char *buf, unsigned len);
int main(void)
{
    const uint8_t *s;
    {
        uint8_t t[3] = {97, 98, 99};
        s = t;
    }
    return adler32(1, s, 3) == 0;
}
