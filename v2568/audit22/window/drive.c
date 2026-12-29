#include "library.h"

#include <stdio.h>
#include <stdlib.h>
#include <time.h>

bool reference_total(const int64_t months[static 12], size_t first, size_t last,
                     int64_t *amount);

static const int64_t totals_through_month[13] = {
    0, 128870, 258870, 265440, 265440, 265440, 265440,
    265440, 265440, 265440, 265440, 265440, 265440
};

static size_t choice(size_t i) {
    return i == 14 ? SIZE_MAX : i;
}

static double check(bool pank, const uint8_t *csv, size_t len, bool december) {
    int64_t months[12] = {128870, 130000, 6570};
    months[11] = december;
    size_t accepted = 0, rejected = 0;
    const clock_t begin = clock();
    for (size_t i = 0; i < 15; ++i) {
        for (size_t j = 0; j < 15; ++j) {
            const size_t first = choice(i), last = choice(j);
            const bool valid = first <= last && last <= 12;
            const int64_t poison = -1;
            int64_t observed = poison;
            const int64_t expected = valid
                ? totals_through_month[last] - totals_through_month[first] +
                  (december && first <= 11 && last == 12)
                : poison;
            const bool success = pank ? expense_total(csv, len, first, last, &observed)
                                      : reference_total(months, first, last, &observed);
            if (success != valid || observed != expected) {
                fprintf(stderr, "%s december=%d first=%zu last=%zu disagreed\n",
                        pank ? "Pank" : "C", december, first, last);
                exit(1);
            }
            accepted += success;
            rejected += !success;
        }
    }
    printf("%s, December=%d: %zu values match, %zu rejected with output intact\n",
           pank ? "Pank" : "C", december, accepted, rejected);
    return (double)(clock() - begin) / CLOCKS_PER_SEC;
}

int main(int argc, char **argv) {
    if (argc != 3)
        return 2;
    for (int fixture = 0; fixture < 2; ++fixture) {
        FILE *file = fopen(argv[fixture + 1], "rb");
        if (!file)
            return 2;
        uint8_t csv[1024];
        const size_t len = fread(csv, 1, sizeof(csv), file);
        const bool read_ok = feof(file) && !ferror(file);
        fclose(file);
        if (!read_ok)
            return 2;
        const double c = check(false, csv, len, fixture);
        const double pank = check(true, csv, len, fixture);
        printf("CPU: C fixed monthly amounts %.6f s, Pank CSV and sheet %.6f s\n", c, pank);
    }
    return 0;
}
