# syntax=docker/dockerfile:1.7
# 阿栖全栈开发镜像：QQ/NapCat/Xvfb + Python 3.12 + AstrBot + 本地嵌入依赖。
# 代码与运行态不入镜像，由 compose 把仓库挂到 /opt/qqbot（一个宿主一个她）。
ARG NAPCAT_TAG=v4.18.42
FROM mlikiowa/napcat-docker:${NAPCAT_TAG}

ENV DEBIAN_FRONTEND=noninteractive \
    TZ=Asia/Shanghai \
    PATH=/root/.local/bin:/opt/venv/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin \
    AQI_ROOT=/opt/qqbot \
    AQI_MUD=/opt/qqbot/mud \
    AQI_DATA=/opt/qqbot/data \
    UV_LINK_MODE=copy \
    NAPCAT_UID=0 \
    NAPCAT_GID=0

RUN apt-get update && apt-get install -y --no-install-recommends \
      git ffmpeg procps rsync ca-certificates tini libgl1 libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# 独立 Python 3.12：base 是 Ubuntu 22.04，系统 Python 是 3.10。
RUN curl -LsSf https://astral.sh/uv/0.8.22/install.sh | sh
COPY requirements.txt /tmp/requirements.txt
RUN uv python install 3.12 \
 && uv venv /opt/venv --python 3.12 \
 && uv pip install --python /opt/venv/bin/python -r /tmp/requirements.txt \
 && uv tool install --python 3.12 "astrbot==4.29.3"

# 面板/自检沿用宿主路径：/opt/QQ/.../napcat/config/webui.json -> /app/napcat/config/webui.json
RUN mkdir -p /opt/QQ/resources/app/app_launcher /opt/astrbot/data \
 && ln -sfn /app/napcat /opt/QQ/resources/app/app_launcher/napcat

# OneBot 模板：本机 HTTP 3000（spontaneous/healthcheck 用）+ 反向 WS 到 AstrBot 6199
COPY docker/onebot11.json /app/templates/aqi.json

COPY docker/entrypoint.sh /usr/local/bin/aqi-entrypoint
COPY docker/healthcheck.sh /usr/local/bin/aqi-healthcheck
RUN chmod +x /usr/local/bin/aqi-entrypoint /usr/local/bin/aqi-healthcheck

WORKDIR /opt/qqbot
EXPOSE 6099 6185
ENTRYPOINT ["/usr/bin/tini", "--", "/usr/local/bin/aqi-entrypoint"]
