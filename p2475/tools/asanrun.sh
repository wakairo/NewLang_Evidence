# stdin: files; any sanitizer report is printed
xargs -P4 -n1 bash -c 'o=$(ASAN_OPTIONS=detect_leaks=1 timeout 100 /home/user/w/asan/newlangc "$0" 2>&1 >/dev/null); r=$?; echo "$o" | grep -qE "Sanitizer|runtime error" && echo "ASAN $0"; [ $r = 124 ] && echo "TIMEOUT $0"; true'
