FROM debian:bookworm-slim@sha256:8fc23199a66929a35c183c2592c022cd5a99f07fd512fc0e1b9cee4b7329fe2c
RUN apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
        cmark cmark-gfm python3-markdown node-markdown-it nodejs \
        php-cli php-league-commonmark pulldown-cmark time \
    && apt-get clean
WORKDIR /bench
