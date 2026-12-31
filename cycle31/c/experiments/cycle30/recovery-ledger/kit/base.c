#include <stddef.h>
#include <stdint.h>

enum { FRAME = 16, IMAGE = 512, DISK = 1025, RAM = 768, RESULT = 1555 };
enum { OK, BAD, MISSING, FULL, BUSY, CONFLICT, STALE, GONE };

static inline unsigned word(const uint8_t *p, size_t offset)
{
    return p[offset] + 256u * p[offset+1];
}

static inline void put_word(uint8_t *p, size_t offset, unsigned value)
{
    p[offset] = (uint8_t)value;
    p[offset+1] = (uint8_t)(value/256u);
}

static inline void write_entry(uint8_t *out, size_t index, unsigned offset, uint8_t value)
{
    put_word(out, FRAME+3*index, offset);
    out[FRAME+3*index+2]=value;
}

int32_t ledger_step(const uint8_t *cmd,size_t cmd_len,const uint8_t *disk,size_t disk_len,
                    uint8_t *ram,size_t ram_len,uint8_t *out,size_t out_len)
{
    if (cmd_len!=FRAME || disk_len!=DISK || ram_len!=RAM || out_len!=RESULT)
        return 1;
    (void)cmd;
    (void)disk;
    (void)ram;
    for (size_t i=0;i<FRAME;++i) out[i]=0;
    out[0]=BAD;
    return 0;
}
