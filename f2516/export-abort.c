#include <stdlib.h>
#include <stdio.h>
void abort(void){ puts("my abort returns"); }
int main(void){ int *p = 0; if(!p) abort(); puts("went on after the failed check"); }
