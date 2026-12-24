FROM ubuntu:24.04 AS common
ARG ORCA_VERSION=v1.4.312
ARG TARGETARCH
ENV DEBIAN_FRONTEND=noninteractive

# Install GitHub CLI
RUN (type -p wget >/dev/null || (apt-get update &&  apt-get install wget ca-certificates -y)) \
	&& mkdir -p -m 755 /etc/apt/keyrings \
	&& out=$(mktemp) && wget -nv -O$out https://cli.github.com/packages/githubcli-archive-keyring.gpg \
	&& cat $out | tee /etc/apt/keyrings/githubcli-archive-keyring.gpg > /dev/null \
	&& chmod go+r /etc/apt/keyrings/githubcli-archive-keyring.gpg \
	&& mkdir -p -m 755 /etc/apt/sources.list.d \
	&& echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/githubcli-archive-keyring.gpg] https://cli.github.com/packages stable main" | tee /etc/apt/sources.list.d/github-cli.list > /dev/null \
	&& apt-get update \
	&& apt-get install gh -y

RUN apt-get update && apt-get install -y --no-install-recommends \
      bash bubblewrap ca-certificates curl gosu file git jq openssh-client procps ripgrep libstdc++6 sudo build-essential pkg-config python3 python3-venv unzip zip less nano \
    && rm -rf /var/lib/apt/lists/*

# Coder CLI for remote workspaces
RUN curl -fsSL https://coder.com/install.sh -o /tmp/install-coder.sh \
    && sh /tmp/install-coder.sh --method standalone \
    && rm /tmp/install-coder.sh \
    && coder version

RUN useradd --create-home --shell /bin/bash orca
RUN echo 'orca ALL=(ALL:ALL) NOPASSWD: ALL' > /etc/sudoers.d/orca \
    && chmod 0440 /etc/sudoers.d/orca && visudo -cf /etc/sudoers \
    && gosu orca sudo -n true
COPY --chmod=755 docker-entrypoint.sh /usr/local/bin/orca-entrypoint
WORKDIR /home/orca
ENV PATH=/home/orca/.local/bin:${PATH} \
    CODER_CONFIG_DIR=/home/orca/.config/coderv2
EXPOSE 6768
ENTRYPOINT ["/usr/local/bin/orca-entrypoint"]

FROM common AS electron
ENV ORCA_SERVE_RUNTIME=electron LIBGL_ALWAYS_SOFTWARE=1
RUN apt-get update && apt-get install -y --no-install-recommends \
    dbus dbus-user-session xvfb xauth libgtk-3-0t64 libnss3 libgbm1 libdrm2 libasound2t64 \
    libcups2t64 libxkbcommon0 libx11-xcb1 libxcb-dri3-0 libxcomposite1 libxdamage1 \
    libxfixes3 libxrandr2 libxrender1 libxss1 libxtst6 && rm -rf /var/lib/apt/lists/*
RUN set -eu; case "$TARGETARCH" in \
 amd64) asset=orca-linux.AppImage; hash=6ddf0a7a4e2f00123103392e1720277a2aed92fe94cafe3acb8dbad5a49e8f72 ;; \
 arm64) asset=orca-linux-arm64.AppImage; hash=d872be44bccadb7c32465ae5502d79ff706ac6559edb4006ef609c9abaaf3450 ;; \
 *) exit 1 ;; esac; \
 curl -fsSL --retry 3 "https://github.com/stablyai/orca/releases/download/$ORCA_VERSION/$asset" -o /tmp/orca.AppImage; \
 echo "$hash  /tmp/orca.AppImage" | sha256sum -c -; \
 chmod +x /tmp/orca.AppImage; cd /opt; /tmp/orca.AppImage --appimage-extract >/dev/null; \
 mv squashfs-root orca; chmod -R a+rX orca; rm /tmp/orca.AppImage; \
 cd /opt/orca/resources/bin; if [ ! -x orca-ide ]; then test -x orca && ln -s orca orca-ide; fi
ENV PATH=/opt/orca/resources/bin:${PATH}

FROM common AS orcad
ENV PATH=/opt/orca-server/bin:${PATH}
RUN set -eu; case "$TARGETARCH" in \
 amd64) arch=x64; hash=24e8a7cf4f11195c873df6f47cbb540247fcff341c72b7b5dde8e7b7eb904a94 ;; \
 arm64) arch=arm64; hash=06c17918aae27058f58f50fd2155aa136f8c58642d0946751a4c8af100712a84 ;; \
 *) exit 1 ;; esac; \
 curl -fsSL --retry 3 "https://github.com/stablyai/orca/releases/download/$ORCA_VERSION/orca-server-linux-$arch.tar.gz" -o /tmp/server.tgz; \
 echo "$hash  /tmp/server.tgz" | sha256sum -c -; \
 mkdir /opt/orca-server; tar xzf /tmp/server.tgz -C /opt/orca-server --strip-components=1; rm /tmp/server.tgz

RUN orca-ide serve --help && orca-ide pair --help

# Chrome for Testing (stable) and the native driver from Orca's pnpm-lock.yaml.
ARG CHROME_VERSION=159.0.8154.112
ARG AGENT_BROWSER_VERSION=0.45.0
ENV ORCA_BROWSER_EXECUTABLE=/opt/chrome/chrome
RUN apt-get update && apt-get install -y --no-install-recommends \
    fonts-liberation libgtk-3-0t64 libnss3 libgbm1 libasound2t64 libcups2t64 \
    libx11-xcb1 libxss1 libxtst6 && rm -rf /var/lib/apt/lists/*
RUN set -eu; case "$TARGETARCH" in \
 amd64) arch=x64; platform=linux64; \
    chrome_hash=6b10f4a9d82f26bff4c2ad4884f3ff955245de7cd8c9ec0745eee485fdd2f4eb; \
    integrity='3Ep+BDxFHLEqPElw/68w1OWJNs+/ucQ9RvJ47O2weqsXCLvjiDF2pmVhteXcMgbH0hUI3QK6+LG3/2ZIuC2jBQ==' ;; \
 arm64) arch=arm64; platform=linux-arm64; \
    chrome_hash=e843c235a8544e90d5db31d8113d49b3cffc40e57e3701280791a455c2994b5d; \
    integrity='CpYFt3QaKtnKoytgXHt/pdQjN5ZSC179YrXXhLATEGxNhyJgfuSyHGPrAtfSJ1EKDEWwhcf7Lm1yn7UKBiT8XQ==' ;; \
 *) exit 1 ;; esac; \
 curl -fsSL --retry 3 "https://storage.googleapis.com/chrome-for-testing-public/$CHROME_VERSION/$platform/chrome-$platform.zip" -o /tmp/chrome.zip; \
 echo "$chrome_hash  /tmp/chrome.zip" | sha256sum -c -; \
 unzip -q /tmp/chrome.zip -d /opt; mv "/opt/chrome-$platform" /opt/chrome; \
 pkg="cli-linux-$arch-gnu"; driver="/opt/orca-server/orcad/agent-browser-linux-$arch"; \
 curl -fsSL --retry 3 "https://registry.npmjs.org/@agent-browser/$pkg/-/$pkg-$AGENT_BROWSER_VERSION.tgz" -o /tmp/driver.tgz; \
 hash=$(echo "$integrity" | base64 -d | od -An -tx1 -v | tr -d ' \n'); \
 echo "$hash  /tmp/driver.tgz" | sha512sum -c -; \
 tar xOf /tmp/driver.tgz package/bin/agent-browser > "$driver"; chmod 755 "$driver"; \
 rm /tmp/chrome.zip /tmp/driver.tgz; "$driver" --version; "$ORCA_BROWSER_EXECUTABLE" --version

# Orcad includes the optional driver in its artifact digest. Record the new
# identity using the bundled preflight so startup still checks the entire set.
RUN set -eu; cd /opt/orca-server/orcad; \
    ../runtimes/*/bin/node orcad-server.js --orcad-startup-preflight "$(cat /proc/sys/kernel/random/uuid)" > /tmp/preflight.json; \
    jq -er '.artifactVersion' /tmp/preflight.json > .version; rm /tmp/preflight.json; \
    install -d -m 700 -o orca -g orca /home/orca/.config; \
    mv /opt/chrome/chrome /opt/chrome/chrome-bin
COPY --chmod=755 chromium /opt/chrome/chrome
