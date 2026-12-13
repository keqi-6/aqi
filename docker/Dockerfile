# syntax=docker/dockerfile:1.7
# 阿栖全栈开发镜像：QQ/NapCat/Xvfb + Python 3.12 + AstrBot + 本地嵌入依赖。
# 代码与运行态不入镜像，由 compose 把仓库挂到 /opt/qqbot（一个宿主一个她）。
#
# 不在 napcat-docker 镜像上继续 apt：它用 dpkg --force-depends 装 LinuxQQ，
# apt 依赖状态是坏的（CI 实测 Unmet dependencies）。这里只借用它的 /opt/QQ 与
# /app 产物，在干净的 ubuntu:22.04 上装运行时依赖（QQ 的库版本与 22.04 对齐）。
# 上游 mlikiowa/napcat-docker 已于 2026-12 从 Docker Hub 下架（404），
# 改用 lmq8267/napcat：同样由官方 linuxqq.deb + NapCat 安装脚本构建，
# 同样提供 /opt/QQ 与 /app/napcat。按 digest 钉住，避免 latest 漂移。
ARG NAPCAT_IMAGE=lmq8267/napcat@sha256:8e83b923e5a4a443a5117e1e9f9d98c4b4a0c17e1696d7fc2de704a240cf12ef
FROM ${NAPCAT_IMAGE} AS napcat

FROM ubuntu:22.04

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
      libnss3 libnotify4 libsecret-1-0 libgbm1 xvfb libasound2 fonts-wqy-zenhei \
      gnutls-bin libglib2.0-0 libdbus-1-3 libgtk-3-0 libxss1 libxtst6 libatspi2.0-0 \
      libx11-xcb1 unzip dbus-user-session curl jq gosu tzdata xdg-utils \
      git ffmpeg procps ca-certificates tini libgl1 libgomp1 libmagic1 rsync \
    && rm -rf /var/lib/apt/lists/*

RUN useradd --no-log-init -d /app napcat

# 借用 napcat-docker 已配好版本配对的 LinuxQQ 与 NapCat 产物
COPY --from=napcat /opt/QQ /opt/QQ
COPY --from=napcat /app /app

# 独立 Python 3.12：系统 Python 是 3.10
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
