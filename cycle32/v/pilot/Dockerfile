# syntax=docker/dockerfile:1
FROM ubuntu@sha256:2cdbdced2e493da98397988c0b9d4da21e8d4e4294a9bda51ee17d2df95e246a AS trust
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates

FROM ubuntu@sha256:2cdbdced2e493da98397988c0b9d4da21e8d4e4294a9bda51ee17d2df95e246a AS base
COPY --from=trust /etc/ssl/certs/ca-certificates.crt /etc/ssl/certs/ca-certificates.crt
ENV DEBIAN_FRONTEND=noninteractive LANG=C.UTF-8 TZ=UTC
# APT verifies the Ubuntu-signed releases and package digests.
RUN --mount=type=secret,id=apt_ca,mode=0444 \
    if [ -s /run/secrets/apt_ca ]; then printf 'Acquire::https::CaInfo "/run/secrets/apt_ca";\n' > /etc/apt/apt.conf.d/99-pilot-ca; fi \
    && sed -i '/^URIs:/c\URIs: https://snapshot.ubuntu.com/ubuntu/20261231T000000Z/' /etc/apt/sources.list.d/ubuntu.sources \
    && apt-get -o Acquire::Check-Valid-Until=false update \
    && apt-get install -y --no-install-recommends \
        ca-certificates cmake make gcc-14 libc6-dev python3 time frama-c-base why3 z3 zstd \
    && dpkg-query -W > /usr/local/share/pilot-packages.tsv \
    && rm -rf /var/lib/apt/lists/* /etc/apt/apt.conf.d/99-pilot-ca

FROM base AS pank_build
RUN --mount=from=tool_inputs,source=pank-source.tar.gz,target=/tmp/pank-source.tar.gz,readonly \
    mkdir -p /build/source \
    && tar -xzf /tmp/pank-source.tar.gz -C /build/source \
    && cmake -S /build/source -B /build/output -DCMAKE_C_COMPILER=/usr/bin/gcc-14 -DCMAKE_BUILD_TYPE=Release -DNEWLANG_FRONTEND_ONLY=ON \
    && cmake --build /build/output --target newlangc --parallel 2

FROM base
COPY --from=pank_build /build/output/newlangc /usr/local/bin/newlangc
RUN --mount=from=tool_inputs,source=cbmc.deb,target=/tmp/cbmc.deb,readonly \
    --mount=from=tool_inputs,source=lean.tar.zst,target=/tmp/lean.tar.zst,readonly \
    --mount=from=tool_inputs,source=formal.tar.gz,target=/tmp/formal.tar.gz,readonly \
    printf '%s\n' \
        'b3721aa541038384d7801ea3aeabbcddc3e8845ac8f1cbff637cf8dec7481ac8  /tmp/cbmc.deb' \
        '47bf4bbd78f70c2e9670598ab7124d92b6efb7330ff33e5fbb4030f6fd72e4e4  /tmp/lean.tar.zst' \
        | sha256sum -c - \
    && dpkg-deb -x /tmp/cbmc.deb /tmp/cbmc \
    && install /tmp/cbmc/usr/bin/cbmc /usr/local/bin/cbmc \
    && mkdir -p /opt/lean /opt/formal-proof-source \
    && tar --zstd -xf /tmp/lean.tar.zst -C /opt/lean --strip-components=1 --wildcards --wildcards-match-slash \
         '*/bin/lean' '*/lib/lean/*.olean*' '*/lib/lean/*.so*' '*/lib/lib*.so*' \
    && tar -xzf /tmp/formal.tar.gz -C /opt/formal-proof-source \
    && rm -rf /tmp/cbmc \
    && ln -s /usr/bin/gcc-14 /usr/local/bin/gcc \
    && newlangc --version && cbmc --version && /opt/lean/bin/lean --version
ENV PATH=/opt/lean/bin:/usr/local/bin:/usr/bin:/bin
WORKDIR /tmp
