#!/bin/bash
# 连接并登录 MUD：状态机推进，失败不重试（防止锁号）
NAME=$(python3 -c "import json;print(json.load(open('/opt/qqbot/mud_creds.json'))['english'])")
python3 /opt/qqbot/mud/login_v3.py
