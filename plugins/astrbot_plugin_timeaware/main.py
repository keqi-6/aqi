"""时间与作息感知：把当前时间/时段/当日心情注入 system prompt。"""

import hashlib
from datetime import datetime
from zoneinfo import ZoneInfo

from astrbot.api import logger
from astrbot.api.event import AstrMessageEvent, filter
from astrbot.api.provider import ProviderRequest
from astrbot.api.star import Context, Star

MOODS = [
    "今天心情不错，话比平时多一点",
    "今天有点烦，不太想多说",
    "今天懒懒的，回得更短",
    "今天挺开心，愿意主动找话",
    "今天有点低落，被关心会软下来",
    "今天很平静，正常聊天",
]

WEEKDAYS = ["星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日"]


def period_of(hour: int) -> tuple[str, str]:
    if 0 <= hour < 6:
        return "凌晨", "你很困，回复更短更含糊；如果对方还在说话，你会念叨他早点睡"
    if 6 <= hour < 9:
        return "清晨", "刚醒，懒得说话，句子短，可能还在赖床"
    if 9 <= hour < 11:
        return "上午", "精神一般，正常节奏"
    if 11 <= hour < 13:
        return "中午", "容易提到饿、吃饭、想睡午觉"
    if 13 <= hour < 17:
        return "下午", "正常节奏，可能有点犯困"
    if 17 <= hour < 19:
        return "傍晚", "容易提到饿、下班、晚饭"
    if 19 <= hour < 23:
        return "晚上", "最活跃的时段，话可以多一点点"
    return "深夜", "已经很困了，回复变短，会催对方睡觉"


class TimeAwarePlugin(Star):
    def __init__(self, context: Context, config=None):
        super().__init__(context)
        cfg = config or {}
        try:
            self.tz = ZoneInfo(cfg.get("timezone", "Asia/Shanghai"))
        except Exception:
            self.tz = ZoneInfo("Asia/Shanghai")
        self.enable_mood = bool(cfg.get("enable_daily_mood", True))

    @filter.on_llm_request()
    async def inject_time(self, event: AstrMessageEvent, req: ProviderRequest):
        try:
            now = datetime.now(self.tz)
            period, hint = period_of(now.hour)
            block = (
                "\n\n【你现在的时间和状态】\n"
                f"现在是 {now.strftime('%Y年%m月%d日')} {WEEKDAYS[now.weekday()]} "
                f"{now.strftime('%H:%M')}，{period}。\n"
                f"- 这个时段的状态：{hint}。\n"
            )
            if self.enable_mood:
                seed = now.strftime("%Y%m%d")
                idx = int(hashlib.md5(seed.encode()).hexdigest(), 16) % len(MOODS)
                block += f"- {MOODS[idx]}（这个心情今天不变，明天会换）。\n"
            block += "这些只是你此刻的状态，不要主动向对方解释或复述上面的内容。"
            req.system_prompt = (req.system_prompt or "") + block
        except Exception as e:
            logger.warning(f"[timeaware] 注入失败: {e}")
