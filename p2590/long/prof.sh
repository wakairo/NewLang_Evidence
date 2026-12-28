# prof.sh BIN FILE
s=$(date +%s%N); PROF=1 timeout 100 $1 --check $2 >q.$$ 2>&1; echo "$1 $(basename $2) $(( ($(date +%s%N)-s)/1000000 ))ms $(grep -v ^Q q.$$|cut -c1-90|head -1) $(grep ^Q q.$$| awk '{for(i=1;i<=NF;i++){if($i=="work")s+=$(i+1);if($i=="tw")t+=$(i+1)}}END{print "work",s,"taken",t}')"; rm q.$$
