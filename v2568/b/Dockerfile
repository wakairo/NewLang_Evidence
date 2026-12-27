# 試験Aの箱（GCC、Clang）に、clang-tidy と、試験Bのコンパイラを入れる
FROM pank-a
RUN apt-get update -q && apt-get install -yq clang-tidy-18 > /tmp/log 2>&1 || { tail -40 /tmp/log; exit 1; }
RUN rm -rf /bench /opt/compiler /opt/cbuild /opt/newlangc
COPY compiler /opt/compiler
RUN cmake -S /opt/compiler -B /opt/cbuild -DNEWLANG_FRONTEND_ONLY=ON -DCMAKE_BUILD_TYPE=Release -DCMAKE_C_COMPILER=gcc-14 -DCMAKE_CXX_COMPILER=g++-14 && cmake --build /opt/cbuild -j"$(nproc)" --target newlangc && cp /opt/cbuild/newlangc /opt/newlangc
COPY sandbox.py variant.py run.h drive.c /bench/
