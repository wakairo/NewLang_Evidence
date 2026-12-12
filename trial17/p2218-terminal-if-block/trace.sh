set -euo pipefail
P=$(cd "$(dirname "$0")" && pwd)
cd "$P/build"
d=$P/baseline
sed '/const bool ordinary_control = nl_control_profile_needs_world(profile);/a\        fprintf(stderr, "ordinary_control=%d dedicated=%d selection=%d\\n", ordinary_control,profile.dedicated,profile.selection);
 /if (admission == COPY_CALL_INVALID)/i\        fprintf(stderr, "copy_call_prepare ready=%d unsupported=%d\\n",admission==COPY_CALL_READY, admission==COPY_CALL_UNSUPPORTED);' "$P/source/src/main.c" > "$P/trace-main.c"
sed '/if (terminates || !copy_call_expression(plan, frame, root->tail, depth))/i\        const NLCheckedNodeView *t=nl_checked_node_view(f,root->tail); fprintf(stderr,"depth=%zu arm=%d root term=%d,tail block=%d tail term=%d,return=%zu items=%zu\\n", depth, nl_checked_node_view(f,f->root)->kind == NL_CHECKED_IF_ARM,root->terminates,t->kind==NL_CHECKED_BLOCK,t->terminates,frame->returns,t->item_count);' "$P/source/src/c17_copy_call_internal.h" > "$P/c17_copy_call_internal.h"
cc -I"$P/source/include" -I"$P/source/src" -std=c17 -O0 "$P/trace-main.c" -o "$P/path-observer" $(sed -e 's/.*-o newlangc  //' CMakeFiles/newlangc.dir/link.txt)
for name in then-{direct,reached,unrendered,deep}-29; do
 rc=0
 "$P/path-observer" "$P/first/$name.nl" > "$d/$name.observed" 2>"$d/$name.path" || rc=$?
 echo "$name status=$rc"
 cat "$d/$name.path"
 cmp "$d/$name.observed" "$d/measure/$name/stdout.stdout"
done
