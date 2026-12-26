/* 今の入口でも、番地を数として並べた範囲を渡せば、同じ二重の解放が起きる */
#include "d.h"
#include <stdint.h>
#include <stdlib.h>
int main(void) { size_t a[2] = {(uintptr_t)malloc(4), 0}; dup(a, 2); free((void *)a[0]); free((void *)a[1]); }
