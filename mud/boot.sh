#!/bin/bash
PWD_STR=$(python3 -c "import json;print(json.load(open('/opt/qqbot/mud_creds.json'))['password'])")
pkill -f 'session[.]py' 2>/dev/null
rm -f /tmp/mud_in.txt /tmp/mud_session.log
sleep 12
(setsid python3 /opt/qqbot/mud/session.py >/tmp/mud_daemon.err 2>&1 &)
waitfor() {
  for i in $(seq 1 25); do
    grep -q "$1" /tmp/mud_session.log 2>/dev/null && return 0
    sleep 1
  done
  return 1
}
waitfor "Input 1 for GBK" && printf '2\n' >> /tmp/mud_in.txt
waitfor "英文名字" && printf 'aqik\n' >> /tmp/mud_in.txt
waitfor "请输入密码" && sleep 2 && printf '%s\n' "$PWD_STR" >> /tmp/mud_in.txt
waitfor "<SUPPORT>" && sleep 1 && printf 'ENTER\n' >> /tmp/mud_in.txt
sleep 3
waitfor ">" && printf 'ENTER\n' >> /tmp/mud_in.txt
sleep 3
