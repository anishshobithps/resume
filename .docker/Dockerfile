ARG PLATFORM=linux/amd64
FROM --platform=${PLATFORM} debian:bookworm-slim@sha256:8fc23199a66929a35c183c2592c022cd5a99f07fd512fc0e1b9cee4b7329fe2c

ARG TINYTEX_VERSION=2026.12
ARG TINYTEX_SHA256=9de970c52b87b7287eca8158e27d9d857e21e5a8ac1cc9fa35efa20e894a1ca4
ARG TLNET_SNAPSHOT=2026/12/15

ENV PATH="/root/.TinyTeX/bin/x86_64-linux:${PATH}"

SHELL ["/bin/bash", "-o", "pipefail", "-c"]

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
      wget xz-utils perl ca-certificates fontconfig gnupg && \
    rm -rf /var/lib/apt/lists/* && \
    wget -qO /tmp/tinytex.tar.xz \
      "https://github.com/rstudio/tinytex-releases/releases/download/v${TINYTEX_VERSION}/TinyTeX-1-linux-x86_64-v${TINYTEX_VERSION}.tar.xz" && \
    echo "${TINYTEX_SHA256}  /tmp/tinytex.tar.xz" | sha256sum -c - && \
    tar -xf /tmp/tinytex.tar.xz -C /root && \
    rm /tmp/tinytex.tar.xz && \
    tlmgr option repository "https://texlive.info/tlnet-archive/${TLNET_SNAPSHOT}/tlnet" && \
    tlmgr update --self && \
    tlmgr install \
      enumitem titlesec xcharter fontaxes mweights carlisle etoolbox \
      xstring geometry xkeyval microtype hyperxmp embedfile

WORKDIR /data
ENTRYPOINT ["pdflatex"]
