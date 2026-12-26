cd /tmp/w
while pgrep -f batch.sh >/dev/null; do sleep 2; done
go() { n=$1; shift; env "$@" python3 run2.py 1 r/$n.jsonl ev/archive/*/*public.jsonl; echo "$n done $(date +%T)" >> batch.log; }
go none2 NLC_CAP=0
go Q256 NLC=Q NLC_PROBE=256
go R256_8M NLC=R NLC_PROBE=256 NLC_CAP=8388608
go R256_2M NLC=R NLC_PROBE=256 NLC_CAP=2097152
go Q256_uneq NLC=Q NLC_PROBE=256 NLC_DROP=1024
go R64_8M NLC=R NLC_PROBE=64 NLC_CAP=8388608
go trap256 NLC=R NLC_PROBE=256 NLC_DROP=2048
go probe16 NLC=R NLC_PROBE=16 NLC_VERIFY=1
go trap16 NLC=R NLC_PROBE=16 NLC_DROP=2048
go vdrop1 NLC=R NLC_VERIFY=1 NLC_DROP=1
go vdrop4 NLC=R NLC_VERIFY=1 NLC_DROP=4
