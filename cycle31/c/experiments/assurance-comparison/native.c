#include <inttypes.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>

int32_t select_bytes(const uint8_t *, size_t, uint8_t *, size_t,
                     uint8_t, uint8_t, uint8_t, uint8_t);

int main(void)
{
    unsigned in_len, out_len, start, count, cutoff, capacity;
    while (scanf("%u %u %u %u %u %u", &in_len, &out_len, &start,
                 &count, &cutoff, &capacity) == 6) {
        uint8_t in[32];
        uint8_t out[32];
        if (in_len > 32u || out_len > 32u || start > 255u || count > 255u ||
            cutoff > 255u || capacity > 255u) {
            return 1;
        }
        for (size_t i = 0; i < sizeof in; ++i) {
            unsigned value;
            if (scanf("%2x", &value) != 1) {
                return 2;
            }
            in[i] = (uint8_t)value;
            out[i] = UINT8_C(167);
        }
        int32_t result = select_bytes(in, in_len, out, out_len,
                                      (uint8_t)start, (uint8_t)count, (uint8_t)cutoff,
                                      (uint8_t)capacity);
        printf("%" PRId32 " ", result);
        for (size_t i = 0; i < sizeof out; ++i) {
            printf("%02x", (unsigned)out[i]);
        }
        putchar(' ');
        for (size_t i = 0; i < sizeof in; ++i) {
            printf("%02x", (unsigned)in[i]);
        }
        putchar('\n');
    }
    return feof(stdin) ? 0 : 3;
}
