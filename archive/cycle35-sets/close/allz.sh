export PATH=/tmp/w/bin14:$PATH; H=/home/user/NewLang_Evidence/archive/cycle34-sets; cd $H; rm -rf /tmp/t35/kz; mkdir -p /tmp/t35/kz; eval "$(sed -n '/^sets()/,/^(.*wait/p' /tmp/t35/all6.sh)"; O=/tmp/s19/p3
python3 whole.py run /tmp/s19/p3 /tmp/t21/sets /tmp/t20/C /tmp/t35/w-p3.tsv > /tmp/t35/w-p3.log 2>&1; python3 whole.py run /tmp/s19/z1 /tmp/t21/sets /tmp/t20/C /tmp/t35/w-z1.tsv > /tmp/t35/w-z1.log 2>&1; python3 whole.py diff /tmp/t35/w-p3.tsv /tmp/t35/w-z1.tsv > /tmp/t35/wz1.diff 2>&1; touch /tmp/t35/w-z1.done
sets /tmp/s19/z1 /tmp/t35/kz; touch /tmp/t35/kz/sets.done
python3 asan.py /tmp/s19/z1s > /tmp/t35/kz/asan.txt 2>&1; touch /tmp/t35/asanz.done
python3 heavy.py /tmp/s19/p3 /tmp/s19/z1 /tmp/t21/sets /tmp/t20/C > /tmp/t35/hv-z1.txt 2>&1; touch /tmp/t35/allz.done
