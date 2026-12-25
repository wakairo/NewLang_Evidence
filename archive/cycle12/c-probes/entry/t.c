#include "p.h"
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <unistd.h>
#include <sys/wait.h>
#define DIE(k,e) do{fflush(stdout);pid_t p=fork();if(!p){close(2);(void)(e);_exit(0);}int s;waitpid(p,&s,0);printf("%s %s\n",(WIFSIGNALED(s)&&WTERMSIG(s)==6)==(k)?"ok":"BAD",#e);}while(0)
int main(void){uint32_t v[8]={1,2,3,4,5,6,7,8};uint64_t r=0;char b[16]="hello";uint8_t o[16];int32_t x=5;
printf("%d %u %u\n",f(v+1,5,v,5),v[1],v[5]);
printf("%d %.5s\n",g(o,5,b,&x,&r),(char*)o);
printf("%d %d\n",g(NULL,77,b,NULL,&r),g(o,4,b,&x,&r));
DIE(0,f(v,0,v,0));DIE(1,f(NULL,0,v,0));DIE(1,f(v,SIZE_MAX,v,SIZE_MAX));DIE(1,f((uint32_t*)((char*)v+1),1,v,1));DIE(0,f((uint32_t*)((char*)v+1),0,v,0));
DIE(1,g((uint8_t*)b,5,b,&x,&r));DIE(1,g((uint8_t*)b+4,1,b,&x,&r));DIE(0,g((uint8_t*)b+5,3,b,&x,&r));DIE(1,g((uint8_t*)&r,8,b,&x,&r));DIE(1,g(o,5,NULL,&x,&r));DIE(1,g(o,5,b,(int32_t*)((char*)&r+1),&r));DIE(0,g((uint8_t*)&x,4,"abcd",&x,&r));
DIE(1,f((uint32_t*)(UINTPTR_MAX-7),4,v,4));}
