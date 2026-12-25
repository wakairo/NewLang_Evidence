#include <stdint.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/wait.h>
#include <unistd.h>
uint8_t cfg_value_kind(const char*); bool cfg_find(const uint8_t*,size_t,uint8_t,size_t*); int32_t table_at(const bool*,const int32_t*,int32_t);
static int bad; 
#define OK(e) do{ if(!(e)){bad++;printf("BAD %s\n",#e);} }while(0)
#define STOP(e) do{ fflush(0); pid_t p=fork(); if(!p){ freopen("/dev/null","w",stderr); (void)(e); _exit(0);} int s; waitpid(p,&s,0); if(!(WIFSIGNALED(s)&&WTERMSIG(s)==6)){bad++;printf("NOSTOP %s\n",#e);} }while(0)
int main(void){ size_t n=77; uint8_t b[32]={5,6,7}; size_t al[4]={0}; struct{uint8_t h[8];size_t n;} adj={{0},0}; bool t[4]={true}; int32_t v=9;
 OK(cfg_value_kind(NULL)==0); OK(cfg_value_kind("")==1); OK(cfg_value_kind("no")==2);
 OK(cfg_find(b,3,7,&n)&&n==2); OK(!cfg_find(b,0,7,&n)&&n==0); OK(!cfg_find((uint8_t*)1,0,7,&n));
 OK(table_at(t,NULL,4)==4); OK(table_at(t,&v,4)==9); t[0]=false; OK(table_at(t,&v,4)==4);
 OK(!cfg_find(adj.h,8,1,&adj.n)); STOP(cfg_find(NULL,0,1,&n)); STOP(cfg_find(NULL,3,1,&n)); STOP(cfg_find(b,3,1,NULL));
 STOP(cfg_find(b,(size_t)PTRDIFF_MAX+1,1,&n)); STOP(cfg_find((uint8_t*)(UINTPTR_MAX-3),8,1,&n));
 STOP(cfg_find((uint8_t*)al,32,1,&al[1])); STOP(cfg_find((uint8_t*)al+1,8,1,&al[1])); OK(!cfg_find((uint8_t*)al,8,1,&al[1])); OK(!cfg_find((uint8_t*)&al[1],0,1,&al[1]));
 STOP(cfg_find(b,3,1,(size_t*)((char*)al+1))); STOP(table_at(t,(int32_t*)((char*)al+1),1)); STOP(table_at(NULL,&v,1)); printf("bad=%d\n",bad); return bad!=0; }
