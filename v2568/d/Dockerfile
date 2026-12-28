# 試験Bの箱 pank-b があれば、その上に作る（setup.sh が選ぶ）。無ければ、道具を初めから入れる
ARG BASE=ubuntu:24.04
FROM ${BASE}
ENV DEBIAN_FRONTEND=noninteractive
RUN command -v clang-tidy-18 > /dev/null || { apt-get update -q && apt-get install -yq gcc-14 g++-14 clang-18 clang-tidy-18 cmake make python3; } > /tmp/log 2>&1 || { tail -40 /tmp/log; exit 1; }
RUN rm -rf /bench /opt/compiler /opt/cbuild /opt/newlangc
COPY compiler /opt/compiler
RUN cmake -S /opt/compiler -B /opt/cbuild -DNEWLANG_FRONTEND_ONLY=ON -DCMAKE_BUILD_TYPE=Release -DCMAKE_C_COMPILER=gcc-14 -DCMAKE_CXX_COMPILER=g++-14 && cmake --build /opt/cbuild -j"$(nproc)" --target newlangc && cp /opt/cbuild/newlangc /opt/newlangc
COPY sandbox.py check_card.py run.h drive.c /bench/
