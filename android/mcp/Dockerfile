FROM node:24-bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends adb ca-certificates \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
ENV MOBILEMCP_DISABLE_TELEMETRY=1
RUN npm install --no-save --no-package-lock --ignore-scripts --no-audit --no-fund \
    @mobilenext/mobile-mcp@1.0.23 @modelcontextprotocol/sdk@1.32.3 \
    && npm cache clean --force

COPY --chmod=755 entrypoint.sh /usr/local/bin/android-mcp
USER node
ENTRYPOINT ["android-mcp"]
