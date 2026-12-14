#include <assert.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

typedef struct {
    size_t threshold;
    size_t ceiling;
    uint8_t channel;
} ChannelWindow;

typedef struct {
    ChannelWindow settings;
    size_t previous;
    bool applied;
} ThresholdEdit;

static ThresholdEdit stage_threshold(ChannelWindow original, size_t requested)
{
    const size_t previous = original.threshold;
    const bool eligible = requested < original.ceiling;
    if (eligible) {
        original.threshold = requested;
    }
    return (ThresholdEdit){ .settings = original, .previous = previous, .applied = eligible };
}

int main(void)
{
    const ChannelWindow current = { .channel = 7, .ceiling = 1024, .threshold = 288 };
    const ThresholdEdit staged = stage_threshold(current, 513);
    const ThresholdEdit refused = stage_threshold(current, 1024);
    assert(staged.settings.threshold == 513 && staged.previous == 288 && staged.applied);
    assert(refused.settings.threshold == 288 && refused.previous == 288 && !refused.applied);
    assert(staged.settings.ceiling == 1024 && staged.settings.channel == 7);
    assert(refused.settings.ceiling == 1024 && refused.settings.channel == 7);
    assert(current.threshold == 288 && current.ceiling == 1024 && current.channel == 7);
    return 0;
}
