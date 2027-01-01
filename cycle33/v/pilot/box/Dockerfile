# One box for both languages. Only package downloads need the network; the compiler source is in the kit.
ARG BASE=framac/frama-c@sha256:c20cef2539b163c4bcb005b26342249bdcc0e9adaf0f53580872fe105a35242a
FROM ${BASE} AS build
USER root
COPY pank/pank-source.tar.gz /tmp/
RUN mkdir /pank && tar xzf /tmp/pank-source.tar.gz -C /pank && cd /pank && mkdir o \
 && flags="$(cat flags)" \
 && ls src/*.c | xargs -P "$(nproc)" -I{} sh -c "gcc-14 $flags -c {} -o o/\$(basename {}).o" \
 && gcc-14 -O3 o/*.o -o /newlangc

FROM ${BASE}
USER root
RUN sed -i 's,http://,https://,' /etc/apt/sources.list.d/* /etc/apt/sources.list 2>/dev/null; \
    apt-get update -q && apt-get install -yq --no-install-recommends cbmc z3 python3 && rm -rf /var/lib/apt/lists/*
COPY --from=build /newlangc /usr/local/bin/newlangc
COPY box/logged.py /opt/logged/logged.py
COPY box/grade.py box/driver.c box/pilot_abi.h /opt/grade/
COPY box/spec /usr/local/bin/spec
ENV PATH=/home/opam/.opam/4.14/bin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
RUN chmod 755 /opt/grade/grade.py /opt/logged/logged.py /usr/local/bin/spec && cd /opt/logged \
 && for t in frama-c cbmc why3 z3 alt-ergo newlangc gcc gcc-14; do ln -s logged.py $t; done \
 && why3 -C /opt/why3.conf config detect && chmod 644 /opt/why3.conf && chmod a+rx /home/opam \
 && newlangc --version && cbmc --version && z3 --version && frama-c -version && gcc-14 --version | head -1
ENV PATH=/opt/logged:/home/opam/.opam/4.14/bin:/usr/local/bin:/usr/bin:/bin WHY3CONFIG=/opt/why3.conf HOME=/tmp LANG=C.UTF-8
ENTRYPOINT []
WORKDIR /work
