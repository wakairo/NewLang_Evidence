#include "book.h"
#include <stdio.h>
#include <string.h>
int main(void){ 
 const char *t="open cash\nopen food\nin cash 12.50\nmove cash food 3.25*2\nshow cash\nlist\nstats\nbars\ntop 2\nfind \"foo\"\nnote \"hello\\nworld\"\ncode \"abcd\"\nundo\nshow food\non 2024-02-29\nrate cash 5\nplan 100 , 5 , 12\ntable\nsum\n";
 static uint8_t out[20000]; size_t n[3]={0};
 int r=book_run((const uint8_t*)t,strlen(t),out,sizeof out,n);
 printf("r %d used %zu lost %zu line %zu\n%.*s",r,n[0],n[1],n[2],(int)n[0],out);
 for(size_t cap=0;cap<200;cap+=7) book_run((const uint8_t*)t,strlen(t),out,cap,n);
 return 0; }
