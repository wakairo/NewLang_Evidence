#!/bin/bash
# 使い方: sites.sh 差し替え前後の木を置いた所 util-linuxのinclude config.hのある所   （木は tree.sh が作る）
set -e; cd "$(dirname "$0")"; W=$1; IN="-I$2 -I$3 -include $3/config.h -D_GNU_SOURCE -D__NO_CTYPE"
python3 sites.py $W/zc/crc32.c write_table -- -I$W/zc -DMAKECRCH >z12.before.tsv; : >z12.after.tsv
python3 sites.py $W/zc/gzread.c gz_load -- -I$W/zc -DHAVE_UNISTD_H >z24.before.tsv
echo '#include "gz_pank.h"' >$W/zp/g.c; python3 sites.py $W/zp/g.c gz_fd,gz_start,gz_at_end,gz_failed,gz_would_block -- -I$W/zp >z24.after.tsv
python3 sites.py $W/uc/lib/mbsalign.c skip_ansi_escape,mbs_nwidth,mbs_safe_nwidth,mbs_safe_encode_to_buffer,mbs_invalid_encode_to_buffer -- $IN >269.before.tsv
python3 sites.py $W/up/lib/mbsalign.c mbs_nwidth,mbs_safe_nwidth,encode,mbs_safe_encode_to_buffer,mbs_invalid_encode_to_buffer,mbs_restart -- -I$W/up/lib $IN >269.after.tsv
for f in z12 z24 269; do for k in before after; do echo "$f $k $(cut -f3 $f.$k.tsv | sort | uniq -c | awk '{printf "%s=%s ",$2,$1}')"; done; done
