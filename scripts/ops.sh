#!/bin/bash
ROOT="${AQI_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"
# 运维入口
case "$1" in
  status)   python3 $ROOT/scripts/healthcheck.py ;;
  restart)
    pkill -x qq; sleep 2; bash $ROOT/scripts/start.sh
    pkill -f 'daemon[.]sh'; sleep 1; (setsid bash $ROOT/mud/daemon.sh >/dev/null 2>&1 &)
    echo "已重启 QQ 与 MUD 守护" ;;
  logs)     tail -n ${2:-40} /tmp/mud_session.log ;;
  snapshot) cd $ROOT/mud && python3 audit.py > /tmp/audit.log 2>&1; cd $ROOT && (cd mud && python3 tests/test_core.py >/tmp/selftest.log 2>&1 || { echo "测试未通过，已阻止提交："; tail -5 /tmp/selftest.log; exit 1; }); cd $ROOT && git add -A && git -c user.email=aqi@local -c user.name=aqi commit -qm "${2:-snapshot}" -q; if git push -q origin main 2>/dev/null; then echo "已提交并推送: $(git log --oneline | head -1)"; else echo "已本地提交（推送失败，稍后自动重试）: $(git log --oneline | head -1)"; fi ;;
  mud)
    # MUD 登录/重连由 CLI 身体负责；这里重启的是承载它的服务。
    python3 $ROOT/mud/svc.py stop cli >/dev/null 2>&1
    python3 $ROOT/mud/svc.py start cli && echo "CLI 身体已重启" ;;
  keepalive)
    # 原来散在 mud/ka.sh 与 mud/restart_keepalive.sh 两份完全重复的脚本里，
    # 零引用零文档。保活重启是运维动作，归这里。
    pkill -f 'keepaliv[e]\.sh'; sleep 1
    (setsid bash $ROOT/mud/keepalive.sh >/dev/null 2>&1 &)
    sleep 1; echo "keepalive 已重启" ;;
  session)
    # 单实例下的会话重启：走 svc 重启 CLI 身体。
    python3 $ROOT/mud/svc.py stop cli >/dev/null 2>&1; sleep 1
    python3 $ROOT/mud/svc.py start cli ;;
  *) echo "用法: ops.sh {status|restart|logs|snapshot|mud|keepalive|session}" ;;
esac
