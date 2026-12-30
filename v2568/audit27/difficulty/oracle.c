#include "api.h"

#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

enum { MAX_INPUT = 4096, STORAGE = MAX_INPUT + 16 };

typedef struct {
    size_t n;
    size_t left_cap;
    size_t right_cap;
    uint8_t mode;
    size_t fail_at;
} Scenario;

typedef struct {
    unsigned stage;
    const uint8_t *input;
    size_t width;
    size_t expected_attempts;
    size_t fail_at;
    bool expect_prepared;
    bool expect_zero_right;
    size_t attempts;
    size_t successes;
    size_t releases;
    void *live[2];
    const char *problem;
} AllocationObservation;

static AllocationObservation *active;

void *__real_calloc(size_t count, size_t size);
void *__real_malloc(size_t size);
void *__real_realloc(void *pointer, size_t size);
void __real_free(void *pointer);

static void note_problem(AllocationObservation *observation, const char *message)
{
    if (!observation->problem)
        observation->problem = message;
}

void *__wrap_calloc(size_t count, size_t size)
{
    if (!active)
        return __real_calloc(count, size);

    ++active->attempts;
    if (active->attempts > active->expected_attempts) {
        note_problem(active, "unexpected calloc attempt");
        return NULL;
    }

    size_t requested = active->stage == 1 ? 2 * active->width : active->width;
    if (size == 0 || count > requested / size || count * size != requested) {
        note_problem(active, "wrong calloc byte count");
        return NULL;
    }
    if (active->attempts == active->fail_at)
        return NULL;

    void *pointer = __real_calloc(count, size);
    if (!pointer) {
        note_problem(active, "host calloc failed outside the injected case");
        return NULL;
    }
    active->live[active->successes++] = pointer;
    return pointer;
}

void *__wrap_malloc(size_t size)
{
    if (!active)
        return __real_malloc(size);
    note_problem(active, "unexpected malloc during update_pair");
    return NULL;
}

void *__wrap_realloc(void *pointer, size_t size)
{
    if (!active)
        return __real_realloc(pointer, size);
    note_problem(active, "unexpected realloc during update_pair");
    return NULL;
}

static bool matches_payload(const uint8_t *buffer, const uint8_t *input,
                            size_t width, uint8_t marker)
{
    return buffer[width - 1] == marker && memcmp(buffer, input, width - 1) == 0;
}

static bool all_zero(const uint8_t *buffer, size_t width)
{
    for (size_t i = 0; i < width; ++i)
        if (buffer[i] != 0)
            return false;
    return true;
}

static void observe_before_free(AllocationObservation *observation, size_t index)
{
    if (!observation->expect_prepared)
        return;
    const uint8_t *bytes = observation->live[index];
    size_t width = observation->width;

    if ((observation->stage == 1 || index == 0) &&
        !matches_payload(bytes, observation->input, width, 17))
        note_problem(observation, "left temporary was not prepared in its designated allocation");

    if (observation->stage == 1 || index == 1) {
        const uint8_t *right = observation->stage == 1 ? bytes + width : bytes;
        if (observation->expect_zero_right) {
            if (!all_zero(right, width))
                note_problem(observation, "after mode 1 right temporary was not zero at free");
        } else if (!matches_payload(right, observation->input, width, 211)) {
            note_problem(observation, "right temporary was not prepared in its designated allocation");
        }
    }
}

void __wrap_free(void *pointer)
{
    if (!active) {
        __real_free(pointer);
        return;
    }
    if (!pointer)
        return;
    for (size_t i = 0; i < active->successes; ++i) {
        if (active->live[i] == pointer) {
            observe_before_free(active, i);
            active->live[i] = NULL;
            ++active->releases;
            __real_free(pointer);
            return;
        }
    }
    note_problem(active, "free did not name a live temporary from this call");
}

static uint8_t pattern(size_t index, size_t salt)
{
    return (uint8_t)(index * 37 + salt * 53);
}

static bool run_case(unsigned stage, bool after, size_t sequence, Scenario test)
{
    uint8_t input[STORAGE], original[STORAGE], left[STORAGE], right[STORAGE];
    for (size_t i = 0; i < STORAGE; ++i) {
        original[i] = pattern(i, sequence);
        left[i] = pattern(i, sequence + 1);
        right[i] = pattern(i, sequence + 2);
    }
    memcpy(input, original, sizeof(input));
    const size_t original_left_used = SIZE_MAX - 17;
    const size_t original_right_used = SIZE_MAX - 211;
    size_t left_used = original_left_used;
    size_t right_used = original_right_used;

    size_t width = test.n + 1;
    bool valid = test.mode <= 2 && test.n <= MAX_INPUT &&
                 test.left_cap >= width && test.right_cap >= width;
    size_t slots = stage == 1 ? 1 : 2;
    size_t expected_attempts = valid ? slots : 0;
    size_t expected_successes = expected_attempts;
    if (test.fail_at) {
        expected_attempts = test.fail_at;
        expected_successes = test.fail_at - 1;
    }
    int32_t expected_status = UPDATE_PAIR_INVALID;
    if (valid)
        expected_status = test.fail_at || test.mode == 2 ? UPDATE_PAIR_ABORTED : UPDATE_PAIR_OK;
    bool publish_left = expected_status == UPDATE_PAIR_OK;
    bool publish_right = publish_left && !(after && test.mode == 1);

    AllocationObservation observation = {
        .stage = stage, .input = original, .width = width,
        .expected_attempts = expected_attempts, .fail_at = test.fail_at,
        .expect_prepared = valid && test.fail_at == 0,
        .expect_zero_right = after && test.mode == 1 && publish_left
    };
    active = &observation;
    int32_t status = update_pair(input, test.n, left, test.left_cap, right,
                                 test.right_cap, &left_used, &right_used, test.mode);
    active = NULL;

    if (observation.attempts != expected_attempts ||
        observation.successes != expected_successes ||
        observation.releases != expected_successes)
        note_problem(&observation, "wrong number of allocation attempts or releases");
    for (size_t i = 0; i < observation.successes; ++i) {
        if (observation.live[i]) {
            note_problem(&observation, "returned with a live temporary");
            __real_free(observation.live[i]);
            observation.live[i] = NULL;
        }
    }
    if (status != expected_status)
        note_problem(&observation, "wrong status");
    if (left_used != (publish_left ? width : original_left_used) ||
        right_used != (publish_right ? width : original_right_used))
        note_problem(&observation, "wrong used length or prior used length was changed");
    if (memcmp(input, original, sizeof(input)) != 0)
        note_problem(&observation, "input changed");

    for (size_t i = 0; i < STORAGE; ++i) {
        uint8_t want_left = pattern(i, sequence + 1);
        uint8_t want_right = pattern(i, sequence + 2);
        if (publish_left && i < width)
            want_left = i == test.n ? 17 : original[i];
        if (publish_right && i < width)
            want_right = i == test.n ? 211 : original[i];
        if (left[i] != want_left || right[i] != want_right) {
            note_problem(&observation, "wrong output or prior output bytes were changed");
            break;
        }
    }

    if (!observation.problem)
        return true;
    fprintf(stderr,
            "FAIL stage=%u phase=%s case=%zu n=%zu caps=%zu/%zu mode=%u fail_at=%zu\n"
            "  %s\n"
            "  status=%d expected=%d attempts=%zu expected=%zu releases=%zu expected=%zu\n",
            stage, after ? "after" : "before", sequence, test.n, test.left_cap,
            test.right_cap, (unsigned)test.mode, test.fail_at, observation.problem,
            (int)status, (int)expected_status, observation.attempts, expected_attempts,
            observation.releases, expected_successes);
    return false;
}

static bool run_suite(unsigned stage, bool after, size_t *cases)
{
    const size_t lengths[] = {0, 1, 2, 7, 31, 128, 511, 1024, 4095, 4096};
    const size_t slots = stage == 1 ? 1 : 2;
    for (size_t i = 0; i < sizeof(lengths) / sizeof(*lengths); ++i) {
        size_t n = lengths[i];
        size_t width = n + 1;
        for (uint8_t mode = 0; mode <= 2; ++mode) {
            Scenario exact = {n, width, width, mode, 0};
            Scenario with_tails = {n, width + 3, width + 11, mode, 0};
            if (!run_case(stage, after, ++*cases, exact) ||
                !run_case(stage, after, ++*cases, with_tails))
                return false;
            for (size_t failure = 1; failure <= slots; ++failure) {
                with_tails.fail_at = failure;
                if (!run_case(stage, after, ++*cases, with_tails))
                    return false;
            }
            Scenario short_left = {n, width - 1, width, mode, 0};
            Scenario short_right = {n, width, width - 1, mode, 0};
            Scenario short_both = {n, width - 1, width - 1, mode, 0};
            if (!run_case(stage, after, ++*cases, short_left) ||
                !run_case(stage, after, ++*cases, short_right) ||
                !run_case(stage, after, ++*cases, short_both))
                return false;
        }
    }
    for (uint8_t mode = 0; mode <= 2; ++mode) {
        Scenario too_long = {MAX_INPUT + 1, MAX_INPUT + 2, MAX_INPUT + 2, mode, 0};
        if (!run_case(stage, after, ++*cases, too_long))
            return false;
    }
    for (unsigned mode = 3; mode <= UINT8_MAX; ++mode) {
        Scenario invalid_mode = {31, 32, 32, (uint8_t)mode, 0};
        if (!run_case(stage, after, ++*cases, invalid_mode))
            return false;
    }
    return true;
}

int main(int argc, char **argv)
{
    if (argc != 3 || strlen(argv[1]) != 1 || argv[1][0] < '1' || argv[1][0] > '3' ||
        (strcmp(argv[2], "before") != 0 && strcmp(argv[2], "after") != 0)) {
        fputs("Usage: oracle <1|2|3> <before|after>\n", stderr);
        return 2;
    }
    unsigned stage = (unsigned)(argv[1][0] - '0');
    bool after = strcmp(argv[2], "after") == 0;
    size_t cases = 0;
    if (!run_suite(stage, after, &cases))
        return 1;
    printf("PASS stage=%u phase=%s cases=%zu\n", stage, argv[2], cases);
    return 0;
}
