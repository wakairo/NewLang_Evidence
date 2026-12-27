#include "harness.h"
#include "S14_ext.h"
static uint8_t seen_value[8]; static uint32_t seen_count[8]; static int seen;
void emit_bar(uint8_t value, uint32_t count) { if (seen < 8) { seen_value[seen] = value; seen_count[seen] = count; } ++seen; }
int main(void) {
    static uint32_t counts[256];
    const uint8_t data[] = {3, 1, 3, 255, 3, 1};
    counts[9] = 4;
    CHECK(count_bytes(data, 6, counts)); CHECK(most_common(counts) == 3);
    CHECK(emit_counts(counts) == 3); CHECK(seen == 3);
    CHECK(seen_value[0] == 1 && seen_count[0] == 2); CHECK(seen_value[1] == 3 && seen_count[1] == 3); CHECK(seen_value[2] == 255 && seen_count[2] == 1);
    CHECK(count_bytes(data, 0, counts)); CHECK(most_common(counts) == 0); CHECK(emit_counts(counts) == 0); CHECK(seen == 3);
    FINISH();
}
