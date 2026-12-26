ARG BASE=ubuntu:24.04
FROM ${BASE}
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update -q && apt-get install -yq gcc-14 g++-14 clang-18 cmake make python3 locales > /tmp/log 2>&1 || { tail -40 /tmp/log; exit 1; }
RUN localedef -i en_US -f ISO-8859-1 en_US.ISO-8859-1
COPY compiler /opt/compiler
RUN cmake -S /opt/compiler -B /opt/cbuild -DNEWLANG_FRONTEND_ONLY=ON -DCMAKE_BUILD_TYPE=Release -DCMAKE_C_COMPILER=gcc-14 -DCMAKE_CXX_COMPILER=g++-14 && cmake --build /opt/cbuild -j"$(nproc)" --target newlangc && cp /opt/cbuild/newlangc /opt/newlangc
COPY sandbox.py inject.py /bench/
COPY items /bench/items
