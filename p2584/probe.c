#include "diagnose.h"
#include <stdlib.h>
#include <string.h>
int main(int c,char**v){static char b[1<<22];size_t n=fread(b,1,sizeof b-1,stdin);char*t=malloc(n+1);memcpy(t,b,n);t[n]=0;NLRepair r={0};(void)c;
NLRefusal q={.text=t,.length=n,.parsed=atoi(v[4])};q.diagnostic.span=(NLSourceSpan){strtoul(v[1],0,10),strtoul(v[2],0,10)};q.diagnostic.diagnostic.code=v[3];
if(!nl_diagnose_syntax(&q,0,&r)||!r.edit_count){puts("none");nl_repair_clear(&r);free(t);return 0;}
printf("0 k 0 0 0 %zu\n",r.edit_count);
for(size_t i=0;i<r.edit_count;i++)printf("%zu %zu %zu\n%s\n",r.edits[i].at.start_byte,r.edits[i].at.end_byte,strlen(r.edits[i].text),r.edits[i].text);
nl_repair_clear(&r);free(t);}
