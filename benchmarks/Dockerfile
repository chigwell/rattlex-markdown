FROM debian:bookworm-slim@sha256:8fc23199a66929a35c183c2592c022cd5a99f07fd512fc0e1b9cee4b7329fe2c AS upstream
RUN apt-get update -qq && apt-get install -y --no-install-recommends \
        ca-certificates curl g++ make cmake
WORKDIR /build
RUN curl -fsSL --retry 3 https://codeload.github.com/commonmark/cmark/tar.gz/eec0eeba6d31189fd828314576494566d539b1e3 -o cmark.tar.gz \
    && echo '8aa5b3f8f4ceea72ff11e9383f06097026e5201756c9297f90d41423b0c7fea6  cmark.tar.gz' | sha256sum -c - \
    && tar -xzf cmark.tar.gz \
    && cmake -S cmark-eec0eeba6d31189fd828314576494566d539b1e3 -B one -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=OFF -DBUILD_SHARED_LIBS=OFF \
    && cmake --build one --parallel 2 --target cmark_exe
RUN curl -fsSL --retry 3 https://codeload.github.com/mity/md4c/tar.gz/7fc1815a5eeba2af7d6120a76202bf59f3b6e6e4 -o md4c.tar.gz \
    && echo '924d9a5443b7fa44a341feb027ae7bfd5db7696278920b17474799dce06ed959  md4c.tar.gz' | sha256sum -c - \
    && tar -xzf md4c.tar.gz \
    && cmake -S md4c-7fc1815a5eeba2af7d6120a76202bf59f3b6e6e4 -B two -DCMAKE_BUILD_TYPE=Release -DBUILD_SHARED_LIBS=OFF \
    && cmake --build two --parallel 2 --target md2html

FROM debian:bookworm-slim@sha256:8fc23199a66929a35c183c2592c022cd5a99f07fd512fc0e1b9cee4b7329fe2c
COPY --from=upstream /build/one/src/cmark /usr/local/bin/cmark-0312
COPY --from=upstream /build/two/md2html/md2html /usr/local/bin/md2html
RUN apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
        cmark cmark-gfm python3-markdown node-markdown-it nodejs \
        php-cli php-league-commonmark pulldown-cmark time \
    && apt-get clean
WORKDIR /bench
