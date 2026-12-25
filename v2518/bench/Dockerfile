ARG BASE=ubuntu:24.04
FROM ${BASE}
COPY setup.sh /bench/
COPY items.json /bench/
RUN bash /bench/setup.sh packages
RUN bash /bench/setup.sh libraries
COPY compiler /opt/compiler
RUN bash /bench/setup.sh compiler
RUN bash /bench/setup.sh item 2
RUN bash /bench/setup.sh item 3
RUN bash /bench/setup.sh item 4
RUN bash /bench/setup.sh item 5
RUN bash /bench/setup.sh item 7
RUN bash /bench/setup.sh item 15
RUN bash /bench/setup.sh item 26
RUN bash /bench/setup.sh item 30
RUN bash /bench/setup.sh item 43
RUN bash /bench/setup.sh item 54
RUN bash /bench/setup.sh item 58
RUN bash /bench/setup.sh item 61
RUN bash /bench/setup.sh item 82
RUN bash /bench/setup.sh item 93
RUN bash /bench/setup.sh item 94
RUN bash /bench/setup.sh item 95
COPY gcc-14 sandbox.py items.json /bench/
