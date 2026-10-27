"""重装/更新 AngelHeart 后，重新打上我们需要的三个补丁：
1) 秘书模型调用 45 秒超时（防锁死）
2) 秘书锁 90 秒自愈（防孤儿锁）
3) 工作账本 running 超时 300→90 秒
幂等：已打过就跳过。
"""
import os, re, shutil

P = "/opt/astrbot/data/plugins/astrbot_plugin_angel_heart"

def patch(rel, fn):
    path = os.path.join(P, rel)
    if not os.path.exists(path):
        print("缺文件:", rel); return
    s = open(path, encoding="utf-8").read()
    s2 = fn(s)
    if s2 != s:
        open(path, "w", encoding="utf-8").write(s2)
        print("已打补丁:", rel)
    else:
        print("已是目标状态:", rel)

def p_analyzer(s):
    if "timeout=45" in s: return s
    return s.replace('''                token = await provider.text_chat(
                    prompt=prompt,
                    contexts=contexts,
                    system_prompt=persona_prompt or None,
                )''','''                import asyncio as _aio
                token = await _aio.wait_for(
                    provider.text_chat(
                        prompt=prompt,
                        contexts=contexts,
                        system_prompt=persona_prompt or None,
                    ),
                    timeout=45,
                )''')

def p_debounce(s):
    if "_secretary_since" not in s:
        s = s.replace("        self._secretary_dispatching: Dict[str, str] = {}",
                      "        self._secretary_dispatching: Dict[str, str] = {}\n        self._secretary_since: Dict[str, float] = {}")
        s = s.replace("                self._secretary_dispatching[record.chat_id] = dispatch_id",
                      "                self._secretary_dispatching[record.chat_id] = dispatch_id\n                self._secretary_since[record.chat_id] = time.time()")
        s = s.replace("            self._secretary_dispatching.pop(chat_id, None)",
                      "            self._secretary_dispatching.pop(chat_id, None)\n            self._secretary_since.pop(chat_id, None)")
    if "判定卡死，自动释放" not in s:
        s = s.replace("                if self._secretary_dispatching.get(record.chat_id):",
'''                if self._secretary_dispatching.get(record.chat_id) and time.time() - self._secretary_since.get(record.chat_id, 0) > 90:
                    logger.warning("AngelHeart: 秘书锁超过 90 秒，判定卡死，自动释放")
                    self._secretary_dispatching.pop(record.chat_id, None)
                    self._secretary_since.pop(record.chat_id, None)
                if self._secretary_dispatching.get(record.chat_id):''')
    return s

def p_ledger(s):
    return s.replace("running_timeout: float = 300.0", "running_timeout: float = 90.0")

patch("core/llm_analyzer.py", p_analyzer)
patch("core/debounce_manager.py", p_debounce)
patch("core/work_ledger.py", p_ledger)

# 配置：如果还不存在，复制我们的频率配置
dst = "/opt/astrbot/data/config/astrbot_plugin_angel_heart_config.json"
src = "/opt/qqbot/patches/angel_heart_config.json"
if not os.path.exists(dst) and os.path.exists(src):
    shutil.copy(src, dst); print("已恢复 AngelHeart 配置")
