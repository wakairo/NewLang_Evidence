#include <stdio.h>
#include <stdbool.h>
#include <stdint.h>
extern uint8_t go(bool);
int main(void){ printf("%u\n", go(true)); }
