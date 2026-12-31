#include <stdint.h>

/*@ assigns \nothing;
  @ ensures \result == v;
  @*/
uint32_t last(uint32_t v)
{
    uint32_t local[2] = {0, 0};
    local[1] = v;
    return local[1];
}
