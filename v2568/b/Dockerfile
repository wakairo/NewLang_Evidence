# 試験Aの箱（コンパイラ、GCC、Clang）に、clang-tidy だけを足す
FROM pank-a
RUN apt-get update -q && apt-get install -yq clang-tidy-18 > /tmp/log 2>&1 || { tail -40 /tmp/log; exit 1; }
RUN rm -rf /bench
COPY sandbox.py variant.py run.h drive.c /bench/
