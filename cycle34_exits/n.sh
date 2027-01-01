export PATH=/tmp/gbin:$PATH OPS=1; K=${K:-/home/user/build/cand/newlangc}; S=${1:-0}; N=${2:-1000}
python3 nest.py $S $N $K; BRK=1 python3 nest.py $S $N $K; BRK=2 python3 nest.py $S $N $K
