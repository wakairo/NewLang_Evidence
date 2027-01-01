#ifndef PILOT_ABI_H
#define PILOT_ABI_H
#include <stdint.h>
void pilot_main(void);
uint64_t pilot_get(uint64_t index);
void pilot_control(uint64_t op_index);
void pilot_out(uint64_t kind, uint64_t a, uint64_t b, uint64_t c);
void pilot_alloc_role(uint64_t role);
uint64_t pilot_storage_len(void);
uint64_t pilot_storage_read(uint64_t index);
uint64_t pilot_storage_write(uint64_t index, uint64_t byte);
uint64_t pilot_storage_commit(uint64_t index, uint64_t marker);
uint64_t pilot_storage_truncate(uint64_t end);
#endif
