#include <stdlib.h>
#include <stdio.h>
int main(void){ volatile size_t n=0; char*p=malloc(8); char*q=realloc(p,n); if(!q){ puts("realloc says failure: old owner returned"); free(p);} }
