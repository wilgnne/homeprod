FROM nvidia/cuda:13.0.2-runtime-ubuntu24.04
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends ca-certificates curl python3 python3-venv libavcodec60 libavformat60 libavutil58 libswscale7
WORKDIR /opt/basalt
RUN curl -fsSL --retry 3 -o /tmp/basalt.tar.gz https://github.com/jesdga95/basalt/releases/download/v0.7.3/basalt-v0.7.3-linux-x64.tar.gz && echo '800395a6520157e02096d9397548e8da0f492077e13b4c8fbc409659132852a3  /tmp/basalt.tar.gz' | sha256sum -c - && tar -xzf /tmp/basalt.tar.gz --strip-components=1 && unlink /tmp/basalt.tar.gz
RUN python3 -m venv .venv && .venv/bin/pip install --no-cache-dir -r requirements.txt
