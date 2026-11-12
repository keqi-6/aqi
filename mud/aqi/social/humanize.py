"""去 AI 味：针对群里短句聊天（不是写文章）。
参考 Wikipedia "Signs of AI writing" 与 humanize-ai-writing / Humanizer-zh 的中文变体。
"""
import re

# 口语里很"AI"的连接词/套话
LEAD = ["首先", "其次", "再者", "另外", "此外", "与此同时", "总的来说", "总而言之", "总之",
        "值得一提的是", "值得注意的是", "不得不说", "说白了", "换句话说", "简单来说",
        "综上所述", "由此可见", "事实上", "实际上", "客观地说", "从这个角度看"]
CANNED = ["作为一个", "希望能帮到你", "有什么可以帮", "如果你愿意", "让我们一起", "在这个",
          "在这个世界上", "某种意义上", "不得不说", "不可否认", "毋庸置疑"]
PATTERNS = [
    (re.compile(r"不是.{0,12}而是"), "不是…而是…"),
    (re.compile(r"不仅.{0,12}更是"), "不仅…更是…"),
    (re.compile(r"既.{1,8}又.{1,8}"), "既…又…"),
    (re.compile(r"[，,、][^，,。]{2,6}[，,、][^，,。]{2,6}[，,、][^，,。]{2,6}"), "三连排比"),
    (re.compile(r"（[^）]{2,20}）|\([^)]{2,20}\)"), "括号补充"),
    (re.compile(r"[。！？!?]\s*$"), "句末标点"),
    (re.compile(r"(大抵如此|就是这样|仅此而已|这就是生活|大概吧)$"), "升华式结尾"),
]

def hits(text):
    t = (text or "").strip()
    out = []
    for w in LEAD:
        if w in t: out.append(("开头套话:" if t.startswith(w) else "连接词:") + w)
    for w in CANNED:
        if w in t: out.append("套话:" + w)
    for rx, name in PATTERNS:
        if rx.search(t): out.append(name)
    if len(t) > 60: out.append("太长")
    return out

def score(text):
    return len(hits(text))

def clean(text):
    """轻量后处理：不重写，只削掉最像 AI 的部分。"""
    t = (text or "").strip()
    changed = False
    for w in LEAD:
        if t.startswith(w):
            t = t[len(w):].lstrip("，,：: ")
            changed = True
            break
    t = re.sub(r"（[^）]{2,20}）|\([^)]{2,20}\)", "", t)
    # 去掉句末的升华/总结
    t = re.sub(r"[，,；;]?\s*(大抵如此|仅此而已|大概吧|就是这样)[。！？!?]?$", "", t)
    # 多感叹号收成一个
    t = re.sub(r"[！!]{2,}", "！", t)
    t = re.sub(r"[。]{2,}", "。", t)
    return t.strip("，,；; ").strip()

def shape(text, max_parts=2):
    """把一段回复收成“最多 max_parts 段、无空行”的聊天形状。

    段数由调用方给（群 3、私聊 0=不限），不要在这里写死：
    10-28 现场是三条挤一个气泡，根因是两处各写了一份阈值。

    现场：10-28 14:21 三条挤一个气泡 + 诡异空行；源头不约束时，
    宿主分段是否生效取决于群聊 smart_wakeup 标记，不能依赖。
    - 空行/多换行先并成单换行；
    - 段数超过 max_parts 时，多出的并进最后一段（用“；”连接）；
    - 首尾空白去掉，不产生空段。
    """
    t = str(text or "").replace("\r\n", "\n").replace("\r", "\n")
    parts = [p.strip() for p in re.split(r"\n+", t) if p.strip()]
    if not parts:
        return ""
    # max_parts<=0：不压段数（私聊保持自己的节奏），只去空行
    n = int(max_parts or 0)
    if n > 0 and len(parts) > n:
        head = parts[:n - 1]
        tail = "；".join(parts[n - 1:])
        parts = head + [tail]
    return "\n".join(parts).strip()


def hint():
    return ("说话像在群里打字：短、省字、可以没头没尾。"
            "别用首先/其次/总之/值得一提的是；别排比；别括号解释；别在句末总结升华；"
            "别每句都完整。想到哪说到哪，说半句也行。")

if __name__ == "__main__":
    for s in ["首先，我觉得这个地方不错（笑）", "不是不想去，而是太远了", "大抵如此", "在桥头看鱼"]:
        print(s, "->", score(s), hits(s), "=>", clean(s))
