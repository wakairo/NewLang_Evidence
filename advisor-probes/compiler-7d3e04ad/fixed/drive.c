#include <stdio.h>
unsigned char go(unsigned char*,unsigned char);unsigned char as_written(unsigned char*,unsigned char);
int main(){unsigned char n=0;printf("advice %d\n",go(&n,100));printf("as written %d\n",as_written(&n,100));}
