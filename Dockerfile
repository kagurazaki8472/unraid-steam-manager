FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive \
    UID=99 \
    GID=100 \
    HOME=/serverdata

RUN dpkg --add-architecture i386 && \
    apt-get update && \
    apt-get install -y --no-install-recommends \
    ca-certificates curl wget tar unzip bzip2 gzip xz-utils \
    lib32gcc-s1 lib32stdc++6 libc6-i386 lib32z1 \
    tmux jq bc binutils python3 netcat-openbsd file sudo ttyd && \
    rm -rf /var/lib/apt/lists/*

RUN groupadd -f -g ${GID} steam && \
    useradd -u ${UID} -g ${GID} -m -d /serverdata -s /bin/bash steam && \
    mkdir -p /serverdata/servers && \
    chown -R ${UID}:${GID} /serverdata

COPY manager.sh /usr/local/bin/manager
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /usr/local/bin/manager /entrypoint.sh

USER steam
WORKDIR /serverdata
ENTRYPOINT ["/entrypoint.sh"]
