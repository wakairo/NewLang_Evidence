# lowbuild.sh WORKTREE OUT : the compiler of a worktree whose tables end at XLIMIT entries (environment)
export PATH=WORKTREES/bin14:$PATH; cd /tmp/w/$1 && python3 - <<'P'
p='src/semantic.c'; t=open(p).read(); assert t.count("if (count >= NL_SEMANTIC_MAX_ENTRIES ||")==1
t=t.replace("if (count >= NL_SEMANTIC_MAX_ENTRIES ||","if (count >= x_limit() ||",1)
i=t.index("static"); t=t[:i]+'#include <stdlib.h>\nstatic size_t x_limit(void){ static size_t n; if(!n){ const char*e=getenv("XLIMIT"); n=e?(size_t)atoi(e):NL_SEMANTIC_MAX_ENTRIES; } return n; }\n'+t[i:]
open(p,'w').write(t)
P
ninja -C b newlangc 2>&1 | grep -E "error|Linking C exec"; cp b/newlangc OUT/$2; git checkout -q src/semantic.c
