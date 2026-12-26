#include <stdint.h>
#include <stdio.h>
struct s { unsigned long long total; };
__attribute__((noinline)) unsigned long long k(struct s *a, uint64_t *q){ a->total=1; *q=2; return a->total; }
int main(){ struct s x; printf("%llu\n", k(&x,(uint64_t*)&x.total)); 
}
