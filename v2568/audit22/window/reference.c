#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

bool reference_total(const int64_t months[static 12], size_t first, size_t last,
                     int64_t *amount) {
    if (first > last || last > 12)
        return false;
    int64_t sum = 0;
    for (size_t month = first; month < last; ++month) {
        if (months[month] < 0 || months[month] > INT64_MAX - sum)
            return false;
        sum += months[month];
    }
    *amount = sum;
    return true;
}
