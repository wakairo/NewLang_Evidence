#include <stdint.h>
#include <stddef.h>
#include <stdio.h>
#include <string.h>

int32_t ledger_step(const uint8_t *, size_t, const uint8_t *, size_t,
                    uint8_t *, size_t, uint8_t *, size_t);

enum { CMD = 16, DISK = 1025, RAM = 768, OUT = 1555, PAD = 16, MARK = 0xa7 };
static unsigned word(const uint8_t *p) { return p[0] + 256u * p[1]; }

static int digit(char c)
{
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'f') return c - 'a' + 10;
    return -1;
}

static int guard(const uint8_t *p, size_t len)
{
    for (size_t i = 0; i < PAD; ++i)
        if (p[i] != MARK || p[PAD + len + i] != MARK) return 0;
    return 1;
}

static int validate_plan(const uint8_t *out, const uint8_t *disk)
{
    const unsigned count = word(out + 10);
    if (count > 513 || out[0] > 7 || word(out+12) || word(out+14)) return 0;
    for (size_t i = 16 + 3 * count; i < OUT; ++i)
        if (out[i] != MARK) return 0;
    if (count == 0) return 1;
    if (out[0] != 0 || disk[0] > 1) return 0;
    const unsigned other = 1u - disk[0];
    const unsigned base = 1u + 512u * other;
    unsigned char seen[512] = {0};
    for (unsigned i = 0; i + 1 < count; ++i) {
        const unsigned offset = word(out + 16 + 3*i);
        if (offset < base || offset >= base+512 || seen[offset-base]) return 0;
        seen[offset-base] = 1;
    }
    return word(out+16+3*(count-1)) == 0 && out[18+3*(count-1)] == other;
}

int main(void)
{
    uint8_t guarded_cmd[CMD + PAD*2], guarded_disk[DISK + PAD*2];
    uint8_t guarded_ram[RAM + PAD*2], guarded_out[OUT + PAD*2];
    uint8_t disk_before[DISK], cmd_before[CMD], ram_before[RAM];
    uint8_t *cmd=guarded_cmd+PAD, *disk=guarded_disk+PAD;
    uint8_t *ram=guarded_ram+PAD, *out=guarded_out+PAD;
    memset(guarded_cmd,MARK,sizeof guarded_cmd);
    memset(guarded_disk,MARK,sizeof guarded_disk);
    memset(guarded_ram,MARK,sizeof guarded_ram);
    memset(disk,0,DISK);
    memset(ram,0,RAM);

    char line[80], hex[33], mode;
    while (fgets(line,sizeof line,stdin)) {
        if (sscanf(line," %c %32s",&mode,hex) != 2 || strlen(hex) != CMD*2) return 8;
        for (size_t i=0;i<CMD;++i) {
            const int a=digit(hex[2*i]), b=digit(hex[2*i+1]);
            if (a<0 || b<0) return 8;
            cmd[i]=(uint8_t)(16*a+b);
        }
        if (mode=='R') {
            memset(ram,0,RAM);
            puts("-");
            continue;
        }
        memset(guarded_out,MARK,sizeof guarded_out);
        memcpy(disk_before,disk,DISK);
        memcpy(cmd_before,cmd,CMD);
        memcpy(ram_before,ram,RAM);
        const size_t c=CMD-(mode=='A' && cmd[0]==0), d=DISK-(mode=='A' && cmd[0]==1);
        const size_t r=RAM-(mode=='A' && cmd[0]==2), o=OUT-(mode=='A' && cmd[0]==3);
        const int32_t status=ledger_step(cmd,c,disk,d,ram,r,out,o);
        if (!guard(guarded_cmd,CMD) || !guard(guarded_disk,DISK) ||
            !guard(guarded_ram,RAM) || !guard(guarded_out,OUT) ||
            memcmp(cmd_before,cmd,CMD) || memcmp(disk_before,disk,DISK)) {
            puts("memory-contract");
            return 1;
        }
        if (mode=='A') {
            int intact=status==1 && !memcmp(ram_before,ram,RAM);
            for (size_t i=0;i<OUT;++i) intact &= out[i]==MARK;
            puts(intact?"abi":"bad-abi");
            if (!intact) return 1;
            continue;
        }
        if (status || !validate_plan(out,disk)) {
            puts("bad-plan");
            return 1;
        }
        const unsigned count=word(out+10);
        unsigned durable=count;
        if (mode=='Z') durable=0;
        else if (mode=='H') durable=count?(count-1)/2:0;
        else if (mode=='L') durable=count?count-1:0;
        else if (mode!='N' && mode!='F') return 8;
        for (unsigned i=0;i<durable;++i) disk[word(out+16+3*i)]=out[18+3*i];
        if (mode!='N') {
            memset(ram,0,RAM);
            printf("cut:%d\n",count!=0);
        } else {
            for (size_t i=0;i<10;++i) printf("%02x",(unsigned)out[i]);
            printf(":%d\n",count!=0);
        }
    }
    return ferror(stdin)?8:0;
}
