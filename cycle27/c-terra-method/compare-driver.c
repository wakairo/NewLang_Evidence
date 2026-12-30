#include <assert.h>
#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

size_t run(const uint8_t *, size_t, size_t);

#ifdef COUNT_FUNCTIONS
static uintptr_t watch_lookup;
static uintptr_t watch_path;
static uint64_t calls, lookup_calls, path_calls;

__attribute__((no_instrument_function))
void __cyg_profile_func_enter(void *function, void *site)
{
    (void)site;
    ++calls;
    lookup_calls += (uintptr_t)function == watch_lookup;
    path_calls += (uintptr_t)function == watch_path;
}

__attribute__((no_instrument_function))
void __cyg_profile_func_exit(void *function, void *site)
{
    (void)function;
    (void)site;
}
#endif

int main(int argc, char **argv)
{
#ifdef COUNT_FUNCTIONS
    if (argc != 3)
        return 2;
    watch_lookup = (uintptr_t)strtoumax(argv[1], NULL, 16);
    watch_path = (uintptr_t)strtoumax(argv[2], NULL, 16);
    if (!watch_lookup || !watch_path)
        return 2;
#else
    (void)argc;
    (void)argv;
#endif
    const size_t sizes[] = {100, 1000, 10000};
    for (size_t k = 0; k < sizeof(sizes) / sizeof(sizes[0]); ++k) {
        size_t n = sizes[k];
        size_t capacity = 64 * n;
        char *input = malloc(capacity);
        if (!input)
            return 2;
        size_t size = 0;
        for (size_t line = 0; line < 2 * n; ++line) {
            int appended = snprintf(input + size, capacity - size, "10.0.0.1 GET /p%zu 200 5\n", line % n);
            assert(appended > 0 && (size_t)appended < capacity - size);
            size += (size_t)appended;
        }
#ifdef COUNT_FUNCTIONS
        calls = lookup_calls = path_calls = 0;
        size_t observed = run((const uint8_t *)input, size, 2 * n);
        assert(observed == n);
        printf("%zu\t%zu\t%zu\t%" PRIu64 "\t%" PRIu64 "\t%" PRIu64 "\n",
               n, size, observed, calls, lookup_calls, path_calls);
#else
        for (size_t repetition = 0; repetition < 7; ++repetition) {
            clock_t started = clock();
            size_t observed = run((const uint8_t *)input, size, 2 * n);
            double milliseconds = (clock() - started) * 1000. / CLOCKS_PER_SEC;
            assert(observed == n);
            printf("%zu\t%zu\t%zu\t%.4f\n", n, size, observed, milliseconds);
        }
#endif
        free(input);
    }
    return 0;
}
