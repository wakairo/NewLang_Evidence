export ASAN_OPTIONS=detect_leaks=1
find /home/user/NewLang_Compiler /home/user/NewLang_Evidence/p2430 -name '*.nl' | xargs -P4 -I{} sh -c '/tmp/w/ncasan "$1" 2>&1 >/dev/null | grep -qE "Sanitizer|runtime error" && echo BAD "$1"' _ {}
