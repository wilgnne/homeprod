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

COPY --chmod=755 verify-download /usr/local/bin/verify-download

FROM common AS electron
ENV ORCA_SERVE_RUNTIME=electron LIBGL_ALWAYS_SOFTWARE=1
RUN apt-get update && apt-get install -y --no-install-recommends \
    dbus dbus-user-session xvfb xauth libgtk-3-0t64 libnss3 libgbm1 libdrm2 libasound2t64 \
    libcups2t64 libxkbcommon0 libx11-xcb1 libxcb-dri3-0 libxcomposite1 libxdamage1 \
    libxfixes3 libxrandr2 libxrender1 libxss1 libxtst6 && rm -rf /var/lib/apt/lists/*
RUN set -eu; case "$TARGETARCH" in \
 amd64) asset=orca-linux.AppImage ;; \
 arm64) asset=orca-linux-arm64.AppImage ;; \
 *) exit 1 ;; esac; \
 verify-download "https://github.com/stablyai/orca/releases/download/$ORCA_VERSION/$asset" /tmp/orca.AppImage; \
 chmod +x /tmp/orca.AppImage; cd /opt; /tmp/orca.AppImage --appimage-extract >/dev/null; \
 mv squashfs-root orca; chmod -R a+rX orca; rm /tmp/orca.AppImage; \
 cd /opt/orca/resources/bin; if [ ! -x orca-ide ]; then test -x orca && ln -s orca orca-ide; fi
ENV PATH=/opt/orca/resources/bin:${PATH}

FROM common AS orcad
ENV PATH=/opt/orca-server/bin:${PATH}
RUN set -eu; case "$TARGETARCH" in \
 amd64) arch=x64 ;; \
 arm64) arch=arm64 ;; \
 *) exit 1 ;; esac; \
 verify-download "https://github.com/stablyai/orca/releases/download/$ORCA_VERSION/orca-server-linux-$arch.tar.gz" /tmp/server.tgz; \
 mkdir /opt/orca-server; tar xzf /tmp/server.tgz -C /opt/orca-server --strip-components=1; rm /tmp/server.tgz

RUN orca-ide serve --help && orca-ide pair --help

# Chrome for Testing (stable) and the native driver from Orca's pnpm-lock.yaml.
COPY browser.checksums /tmp/browser.checksums
ARG CHROME_VERSION=159.0.8154.112
ARG AGENT_BROWSER_VERSION=0.45.0
ENV ORCA_BROWSER_EXECUTABLE=/opt/chrome/chrome
RUN apt-get update && apt-get install -y --no-install-recommends \
    fonts-liberation libgtk-3-0t64 libnss3 libgbm1 libasound2t64 libcups2t64 \
    libx11-xcb1 libxss1 libxtst6 && rm -rf /var/lib/apt/lists/*
RUN set -eu; case "$TARGETARCH" in \
 amd64) arch=x64; platform=linux64 ;; \
 arm64) arch=arm64; platform=linux-arm64 ;; \
 *) exit 1 ;; esac; \
 verify-download "https://storage.googleapis.com/chrome-for-testing-public/$CHROME_VERSION/$platform/chrome-$platform.zip" /tmp/chrome.zip; \
 unzip -q /tmp/chrome.zip -d /opt; mv "/opt/chrome-$platform" /opt/chrome; \
 pkg="cli-linux-$arch-gnu"; driver="/opt/orca-server/orcad/agent-browser-linux-$arch"; \
 verify-download "https://registry.npmjs.org/@agent-browser/$pkg/-/$pkg-$AGENT_BROWSER_VERSION.tgz" /tmp/driver.tgz; \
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
