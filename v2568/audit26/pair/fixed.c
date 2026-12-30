#include <stdint.h>

uint32_t lookup(uint8_t seed, uint8_t selector) {
    const uint8_t values[4] = {seed, 11, 29, 47};
    if (selector < 3) {
        return values[selector];
    }
    return 256;
}
