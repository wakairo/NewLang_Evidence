#include <stdint.h>
#include <stdlib.h>
extern void pilot_control(uint64_t);
extern void pilot_out(uint64_t, uint64_t, uint64_t, uint64_t);
extern uint64_t pilot_storage_write(uint64_t, uint64_t);
extern uint64_t pilot_storage_commit(uint64_t, uint64_t);
void pilot_main(void)
{
    pilot_control(0);
    (void)pilot_storage_write(0, 42);
    (void)pilot_storage_commit(1, 7);
    void *temporary = malloc(8);
    free(temporary);
    pilot_out(0, 0, 0, 0);
}
