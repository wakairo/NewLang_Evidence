cd /tmp/w
go() { n=$1; shift; env "$@" python3 run.py 1 r/$n.jsonl ev/archive/*/*public.jsonl; echo "$n done $(date +%T)" >> batch.log; }
go none NLC_CAP=0
go L NLC=L
go F NLC=F
go R NLC=R
go R64 NLC=R NLC_MIN=64
go R1M NLC=R NLC_CAP=1048576
go R64_1M NLC=R NLC_MIN=64 NLC_CAP=1048576
go L256K NLC=L NLC_CAP=262144
go verify NLC=R NLC_VERIFY=1
for d in 1 2 4 8 16 32 64 128 256 512; do go drop$d NLC=R NLC_DROP=$d; done
