"""QQ 回复的时间预算：主 LLM 已慢时，跳过可选改写，避免尾部叠加。"""


def should_rewrite(latency_s, score, budget=6.0, min_score=2):
    try:
        return float(latency_s or 0) < float(budget) and int(score or 0) >= int(min_score)
    except Exception:
        return False
