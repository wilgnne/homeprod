FROM ghcr.io/getpaseo/paseo:0.21.6@sha256:a2cf4bfc3613555839dba824d095ad8d2268145c61ddd4607e8948383763bb79

# The upstream entrypoint initializes volumes and switches to paseo.
USER root
RUN apt-get update && apt-get install -y --no-install-recommends \
    sudo build-essential pkg-config python3 python3-venv jq ripgrep unzip gh \
    && rm -rf /var/lib/apt/lists/* \
    && echo 'paseo ALL=(ALL:ALL) NOPASSWD: ALL' > /etc/sudoers.d/paseo \
    && chmod 0440 /etc/sudoers.d/paseo && visudo -cf /etc/sudoers \
    && gosu paseo sudo -n true

RUN curl -fsSL --retry 3 https://coder.com/install.sh -o /tmp/install-coder.sh \
    && sh /tmp/install-coder.sh --method standalone --prefix /usr/local \
    && rm /tmp/install-coder.sh && gosu paseo coder version

ARG CODEX_VERSION=latest
RUN npm install --cache=/tmp/npm-build -g "@openai/codex@${CODEX_VERSION}" \
    && rm -rf /tmp/npm-build && gosu paseo codex --version

COPY --chmod=755 npm-cache-entrypoint.sh /usr/local/bin/npm-cache-entrypoint
ENTRYPOINT ["/usr/bin/tini", "--", "/usr/local/bin/npm-cache-entrypoint"]
