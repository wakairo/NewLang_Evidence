#include "harness.h"
#include ENTRY_HEADER
int main(void) {
    const uint32_t zero = 0, some = 90, large = 4000; const bool on = true, off = false; const int64_t low = INT64_MIN;
    EQ(effective_timeout(NULL, 30), 30); EQ(effective_timeout(&zero, 30), 0);
    EQ(effective_timeout(&some, 30), 90); EQ(effective_timeout(&large, 30), 3600); EQ(effective_timeout(NULL, 5000), 5000);
    EQ(flag_state(NULL), 2); EQ(flag_state(&on), 1); EQ(flag_state(&off), 0);
    EQ(offset_or_zero(NULL), 0); EQ(offset_or_zero(&low) == INT64_MIN, 1);
    FINISH();
}
