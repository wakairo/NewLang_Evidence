cd /home/user/a21
for k in "$@"; do mkdir -p pw/$k; cp c/$k/depot.c c/$k/run.h c/$k/prove-all pw/$k/; (cd pw/$k; ./prove-all > PROOF.txt 2>&1; echo "$k $? $(tail -1 PROOF.txt)"); done
