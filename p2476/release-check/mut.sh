. /tmp/env.sh; rm -rf /tmp/mt; mkdir /tmp/mt; cd /home/user/p2476; git ls-files -z src include tests/support tests/p2476 | xargs -0 cp --parents -t /tmp/mt
cd /tmp/mt; I="-std=c17 -D_GNU_SOURCE -g -Isrc -Iinclude"; L="/tmp/b/libnewlang_checked_c_node.a /tmp/b/libnewlang_semantic.a"
L="-Wl,--start-group $(ls /tmp/b/libnewlang_*.a | grep -v p534 | tr '\n' ' ') -Wl,--end-group"
G=src/c17_grant_internal.h; C=src/c17_copy_call_internal.h
try(){ cp /home/user/p2476/$G $G; cp /home/user/p2476/$C $C; python3 - "$2" "$3" "$4" <<'P'
import sys
f,a,b=sys.argv[1:];s=open(f).read();assert s.count(a)==1,(a,s.count(a));open(f,'w').write(s.replace(a,b))
P
gcc-14 -Wl,--wrap=nl_raw_apply $I tests/p2476/release_region.c $L -o m 2>m.err || { echo "$1 BUILD"; head -5 m.err; return; }; ./m tests/p2476/two_releases.nl >m.out 2>&1; r=$?; echo "$1 rc=$r $(tail -1 m.out|cut -c1-110)"; }
try control $G "Leave the output" "Leave the output"
try no-copy-plan-check $C "node->type == plan->unit && c17_release_region(c, a, b)" "node->type == plan->unit"
try no-grant-check $G "a && b && c17_release_region(c, a, b) &&" "a && b &&"
try no-region-equal $G "bytes.occupancy.region == owner.allocation_region" "1"
try no-nonzero $G "           owner.allocation_region &&
" ""
try no-upper $G "owner.allocation_region <= c->region_count" "1"
try no-start $G "bytes.occupancy.start == 0" "1"
try no-length $G "bytes.occupancy.length ==
               c->regions[owner.allocation_region - 1].view.size" "1"
