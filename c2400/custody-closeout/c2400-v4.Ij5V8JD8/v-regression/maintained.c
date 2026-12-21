#include <assert.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdlib.h>

typedef struct {
    uint8_t channel;
    uint8_t route;
    uint8_t qos;
    bool enabled;
} SetupRequest;

typedef struct {
    uint8_t channel;
    uint8_t route;
    uint8_t qos;
} Snapshot;

typedef struct {
    uint8_t channel;
} ChannelDraft;

typedef struct {
    uint8_t route;
    uint8_t qos;
} RouteDraft;

typedef enum {
    APPLIED = 0,
    NO_CHANNEL = 1,
    NO_ROUTE = 2,
    WITHDRAWN = 3
} StageStatus;

typedef struct {
    StageStatus status;
    Snapshot current;
} AppliedConfig;

typedef struct {
    StageStatus status;
    Snapshot candidate;
} StageOutcome;

static StageOutcome inspect_drafts(const ChannelDraft *channel, const RouteDraft *route)
{
    return (StageOutcome){
        .status = APPLIED,
        .candidate = {channel->channel, route->route, route->qos},
    };
}

static StageOutcome stage_config(SetupRequest request)
{
    ChannelDraft *first = malloc(sizeof *first);
    if (first == NULL) {
        return (StageOutcome){.status = NO_CHANNEL};
    }
    *first = (ChannelDraft){request.channel};

    StageOutcome outcome = {.status = NO_ROUTE};
    RouteDraft *second = malloc(sizeof *second);
    if (second != NULL) {
        *second = (RouteDraft){request.route, request.qos};
        if (request.enabled) {
            outcome = inspect_drafts(first, second);
        } else {
            outcome = (StageOutcome){.status = WITHDRAWN};
        }
        free(second);
    }

    free(first);
    return outcome;
}

static AppliedConfig apply_config(SetupRequest request, Snapshot previous)
{
    const StageOutcome outcome = stage_config(request);
    if (outcome.status == APPLIED) {
        return (AppliedConfig){outcome.status, outcome.candidate};
    }
    return (AppliedConfig){outcome.status, previous};
}

static void verify(SetupRequest request, StageStatus expected_status, Snapshot expected)
{
    const Snapshot previous = {3, 8, 1};
    const AppliedConfig observed = apply_config(request, previous);
    assert(observed.status == expected_status);
    assert(observed.current.channel == expected.channel);
    assert(observed.current.route == expected.route);
    assert(observed.current.qos == expected.qos);
    assert(previous.channel == 3);
    assert(previous.route == 8);
    assert(previous.qos == 1);
}

int main(void)
{
    const SetupRequest request = {46, 31, 2, true};
    const Snapshot previous = {3, 8, 1};
    const Snapshot updated = {46, 31, 2};
    verify(request, NO_CHANNEL, previous);
    verify(request, NO_ROUTE, previous);
    verify(request, APPLIED, updated);
    const SetupRequest disabled = {46, 31, 2, false};
    verify(disabled, WITHDRAWN, previous);
    return 0;
}
