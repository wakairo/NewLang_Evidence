#include <stdio.h>
#include "t.h"
int main(void){ printf("n=4:%zu n=6:%zu n=2:%zu n=huge:%zu\n", go(4),go(6),go(2),go((size_t)-1)); }
