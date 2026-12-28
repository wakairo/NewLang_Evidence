#include <assert.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#ifdef NL_HEADER
#include NL_HEADER
#endif
int main(void) {
    int32_t v[5] = {-10, 250, 7, 1000, -500};
    int64_t out = 0;
    assert(sensor_sum(v, 5, &out) && out == 747);
    assert(sensor_mean(v, 5, 9) == 149);
    assert(sensor_mean(NULL, 0, 9) == 9);
    assert(sensor_mean(v, 0, 8) == 8);
    assert(sensor_clamp(v, 5, -100, 300) == 2);
    assert(v[0] == -10 && v[1] == 250 && v[2] == 7 && v[3] == 300 && v[4] == -100);
    assert(sensor_label_size("indoor") == 6 && sensor_label_size("") == 0 && sensor_label_size(NULL) == 0);
    return 0;
}
