# syntax=docker/dockerfile:1
FROM ubuntu@sha256:2cdbdced2e493da98397988c0b9d4da21e8d4e4294a9bda51ee17d2df95e246a AS tools
ENV DEBIAN_FRONTEND=noninteractive
RUN --mount=type=cache,target=/var/cache/apt,sharing=locked \
    --mount=type=cache,target=/var/lib/apt/lists,sharing=locked \
    apt-get update && apt-get install -y --no-install-recommends gcc-14 libc6-dev python3
RUN --mount=from=tool_inputs,source=cbmc.deb,target=/tmp/cbmc.deb,readonly \
    printf 'b3721aa541038384d7801ea3aeabbcddc3e8845ac8f1cbff637cf8dec7481ac8  /tmp/cbmc.deb\n' | sha256sum -c - \
    && dpkg-deb -x /tmp/cbmc.deb /tmp/cbmc-dist \
    && install /tmp/cbmc-dist/usr/bin/cbmc /usr/local/bin/cbmc \
    && rm -rf /tmp/cbmc-dist \
    && cbmc --version \
    && dpkg-query -W > /usr/local/share/assurance-packages.tsv

FROM tools AS pank_build
RUN --mount=type=cache,target=/var/cache/apt,sharing=locked \
    --mount=type=cache,target=/var/lib/apt/lists,sharing=locked \
    apt-get update && apt-get install -y --no-install-recommends cmake make
RUN --mount=from=tool_inputs,source=pank-source.tar.gz,target=/tmp/pank-source.tar.gz,readonly \
    mkdir -p /build/source \
    && tar -xzf /tmp/pank-source.tar.gz -C /build/source \
    && cmake -S /build/source -B /build/output -DCMAKE_C_COMPILER=/usr/bin/gcc-14 -DCMAKE_BUILD_TYPE=Release -DNEWLANG_FRONTEND_ONLY=ON \
    && cmake --build /build/output --target newlangc --parallel 2

FROM tools
COPY --from=pank_build /build/output/newlangc /usr/local/bin/newlangc
COPY --chmod=0444 grade.py cases.py native.c proof-harness.c /opt/grader/
RUN chmod 0755 /opt/grader && ln -s /usr/bin/gcc-14 /usr/local/bin/gcc && newlangc --version
WORKDIR /run-experiment
