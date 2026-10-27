#!/bin/bash
# 运维入口
case "$1" in
  status)   python3 ${AQI_ROOT:-/opt/qqbot}/healthcheck.py ;;
  restart)
    pkill -x qq; sleep 2; bash ${AQI_ROOT:-/opt/qqbot}/start.sh
    pkill -f 'daemon[.]sh'; sleep 1; (setsid bash ${AQI_ROOT:-/opt/qqbot}/mud/daemon.sh >/dev/null 2>&1 &)
    echo "已重启 QQ 与 MUD 守护" ;;
  logs)     tail -n ${2:-40} /tmp/mud_session.log ;;
  snapshot) cd ${AQI_ROOT:-/opt/qqbot}/mud && python3 audit.py > /tmp/audit.log 2>&1; cd ${AQI_ROOT:-/opt/qqbot} && (cd mud && python3 tests/test_core.py >/tmp/selftest.log 2>&1 || { echo "测试未通过，已阻止提交："; tail -5 /tmp/selftest.log; exit 1; }); cd ${AQI_ROOT:-/opt/qqbot} && git add -A && git -c user.email=aqi@local -c user.name=aqi commit -qm "${2:-snapshot}" -q; if git push -q origin main 2>/dev/null; then echo "已提交并推送: $(git log --oneline | head -1)"; else echo "已本地提交（推送失败，稍后自动重试）: $(git log --oneline | head -1)"; fi ;;
  mud)      bash ${AQI_ROOT:-/opt/qqbot}/mud/boot.sh && echo "MUD 已重连" ;;
  *) echo "用法: ops.sh {status|restart|logs|snapshot|mud}" ;;
esac
