#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

enum { BOARD_CHANNELS = 4 };

struct channel_trim {
    bool present;
    uint8_t drive;
};

struct trim_table {
    struct channel_trim slot[BOARD_CHANNELS];
};

struct actuator_settings {
    uint8_t drive;
    uint8_t ceiling;
};

enum trim_result {
    TRIM_APPLIED = 0,
    TRIM_ABSENT = 1,
    TRIM_RANGE = 2,
};

static enum trim_result apply_trim(const struct trim_table *board,
                                   size_t channel,
                                   struct actuator_settings *settings)
{
    if (channel >= BOARD_CHANNELS) {
        return TRIM_RANGE;
    }

    const struct channel_trim *slot = &board->slot[channel];
    if (!slot->present) {
        return TRIM_ABSENT;
    }

    settings->drive = slot->drive;
    return TRIM_APPLIED;
}

struct step {
    enum trim_result result;
    struct actuator_settings state;
};

static struct step run_step(const struct trim_table *board, size_t channel,
                            struct actuator_settings *settings)
{
    const enum trim_result result = apply_trim(board, channel, settings);
    return (struct step){ .result = result, .state = *settings };
}

static bool report_step(const char *name, struct step observed,
                        struct step expected)
{
    printf("%s %u %u %u\n", name, (unsigned)observed.result,
           (unsigned)observed.state.drive, (unsigned)observed.state.ceiling);
    return observed.result == expected.result &&
           observed.state.drive == expected.state.drive &&
           observed.state.ceiling == expected.state.ceiling;
}

int main(void)
{
    const struct trim_table board = { .slot = { [2] = { true, 74 } } };
    struct actuator_settings settings = { 17, 193 };

    const struct step applied = run_step(&board, 2, &settings);
    const struct step absent = run_step(&board, 0, &settings);
    const struct step range = run_step(&board, 4, &settings);
    struct actuator_settings fresh = { 17, 193 };
    const struct step fresh_absent = run_step(&board, 0, &fresh);

    const bool applied_ok = report_step("applied", applied,
                                       (struct step){ TRIM_APPLIED, { 74, 193 } });
    const bool absent_ok = report_step("absent", absent,
                                      (struct step){ TRIM_ABSENT, { 74, 193 } });
    const bool range_ok = report_step("range", range,
                                     (struct step){ TRIM_RANGE, { 74, 193 } });
    const bool fresh_ok = report_step("fresh_absent", fresh_absent,
                                     (struct step){ TRIM_ABSENT, { 17, 193 } });
    const bool board_ok = !board.slot[0].present && !board.slot[1].present &&
                          board.slot[2].present && board.slot[2].drive == 74 &&
                          !board.slot[3].present;
    printf("board_unchanged %u\n", (unsigned)board_ok);
    return applied_ok && absent_ok && range_ok && fresh_ok && board_ok
         ? EXIT_SUCCESS : EXIT_FAILURE;
}
