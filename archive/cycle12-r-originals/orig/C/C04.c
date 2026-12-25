#include "harness.h"
#include ENTRY_HEADER
int main(void) {
    const uint8_t text[9] = {'W', 'i', 'k', 'i', 'p', 'e', 'd', 'i', 'a'}; static uint8_t full[6000];
    memset(full, 0xff, sizeof full);
    EQ(adler32(text, 0), 1); EQ(adler32(text, 1), 0x00580058); EQ(adler32(text, 9), 0x11e60398);
    EQ(adler32(full, 6000), 0xa49759eaLL);
    FINISH();
}
