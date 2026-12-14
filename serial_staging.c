#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

struct serial_plan {
    size_t divider;
    uint8_t parity;
};

struct serial_stage {
    struct serial_plan plan;
    uint8_t status;
    size_t ticket;
};

static struct serial_stage stage_divider(struct serial_plan plan, size_t requested,
                                         bool drained, size_t ticket)
{
    if (drained) {
        plan.divider = requested;
    }
    return (struct serial_stage){ .plan = plan, .status = drained ? 0 : 1,
                                  .ticket = ticket };
}

static bool report(const char *label, struct serial_stage observed,
                   struct serial_stage expected)
{
    printf("%s %u %zu %u %zu\n", label, (unsigned)observed.status,
           observed.plan.divider, (unsigned)observed.plan.parity, observed.ticket);
    return observed.plan.divider == expected.plan.divider &&
           observed.plan.parity == expected.plan.parity &&
           observed.status == expected.status && observed.ticket == expected.ticket;
}

int main(void)
{
    const struct serial_plan current = { .divider = 625, .parity = 2 };
    const struct serial_stage changed = stage_divider(current, 312, true, 41);
    const struct serial_stage held = stage_divider(current, 208, false, 42);

    const bool changed_ok = report("staged", changed,
                                  (struct serial_stage){ { 312, 2 }, 0, 41 });
    const bool held_ok = report("busy", held,
                               (struct serial_stage){ { 625, 2 }, 1, 42 });
    printf("caller %zu %u\n", current.divider, (unsigned)current.parity);
    return changed_ok && held_ok && current.divider == 625 && current.parity == 2
         ? EXIT_SUCCESS : EXIT_FAILURE;
}
