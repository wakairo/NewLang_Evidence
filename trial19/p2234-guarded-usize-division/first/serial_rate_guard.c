#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

struct serial_plan { size_t divider; uint8_t parity; };
struct rate_request { size_t clock; size_t rate; };
struct serial_stage { struct serial_plan plan; uint8_t status; size_t ticket; };

static struct serial_stage stage_rate(struct serial_plan plan,
                                      struct rate_request requested,
                                      bool drained, size_t ticket)
{
    if (requested.rate == 0) {
        return (struct serial_stage){ plan, 2, ticket };
    }
    if (drained) {
        plan.divider = requested.clock / requested.rate;
    }
    return (struct serial_stage){ plan, drained ? 0 : 1, ticket };
}

static bool report(const char *label, struct serial_stage result,
                   struct serial_stage expected)
{
    printf("%s %u %zu %u %zu\n", label, (unsigned)result.status,
           result.plan.divider, (unsigned)result.plan.parity, result.ticket);
    return result.status == expected.status && result.ticket == expected.ticket &&
           result.plan.divider == expected.plan.divider &&
           result.plan.parity == expected.plan.parity;
}

int main(void)
{
    const struct serial_plan original = { 625, 2 };
    const struct rate_request valid = { 62400, 200 };
    const struct rate_request invalid = { 62400, 0 };
    const bool staged = report("staged", stage_rate(original, valid, true, 41),
                               (struct serial_stage){ { 312, 2 }, 0, 41 });
    const bool held = report("busy", stage_rate(original, valid, false, 42),
                             (struct serial_stage){ { 625, 2 }, 1, 42 });
    const bool rejected = report("zero", stage_rate(original, invalid, true, 43),
                                 (struct serial_stage){ { 625, 2 }, 2, 43 });
    printf("caller %zu %u\n", original.divider, (unsigned)original.parity);
    return staged && held && rejected && original.divider == 625 && original.parity == 2
         ? EXIT_SUCCESS : EXIT_FAILURE;
}
