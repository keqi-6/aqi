"""统一反思：MUD 经历 + QQ 对话 → 近况 / 心境 / 长期倾向。"""
import json, os, re, sqlite3, urllib.request, datetime

JOURNAL = "/opt/qqbot/mud/journal.jsonl"
STATE = "/opt/qqbot/mud/state.json"
DB = "/opt/astrbot/data/data_v4.db"
CFG = json.load(open("/opt/astrbot/data/cmd_config.json", encoding="utf-8-sig"))
SRC = {x["id"]: x for x in CFG["provider_sources"]}["deepseek_source"]
KEY = SRC["key"][0] if isinstance(SRC["key"], list) else SRC["key"]
API = (SRC.get("api_base") or "https://api.deepseek.com/v1").rstrip("/") + "/chat/completions"

def mud_lines(n=40):
    if not os.path.exists(JOURNAL): return []
    rows = []
    for line in open(JOURNAL, encoding="utf-8"):
        try: rows.append(json.loads(line))
        except Exception: pass
    return [f"{r['t']} 在{r.get('room') or '某处'}：{r['cmd']}" for r in rows[-n:]]

def qq_lines(n=16):
    try:
        c = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
        rows = c.execute("select content from conversations order by updated_at desc limit 4").fetchall()
    except Exception:
        return []
    out = []
    for (content,) in rows:
        try: msgs = json.loads(content)
        except Exception: continue
        for m in msgs[-n:]:
            text = " ".join(p.get("text", "") for p in m.get("content", []) if p.get("type") == "text")
            text = re.sub(r"<system_reminder>.*?</system_reminder>", "", text, flags=re.S).strip()
            if not text: continue
            who = "柯祁" if m.get("role") == "user" else "阿栖"
            out.append(f"{who}: {text[:100]}")
    return out[-24:]

old = {}
if os.path.exists(STATE):
    try: old = json.load(open(STATE, encoding="utf-8"))
    except Exception: old = {}
old_traits = old.get("traits", [])

mud = "\n".join(mud_lines())
qq = "\n".join(qq_lines())
prompt = f"""她在 MUD 江湖里的行为：
{mud or '（暂无）'}

她和你（柯祁）在 QQ 里的对话片段：
{qq or '（暂无）'}

请输出 JSON：
{{
 "recent": "120字以内，她这段时间近况：在江湖做了什么、和柯祁聊了什么、感受如何。第三人称，具体，不编造",
 "mood": "20字以内，此刻心境",
 "new_traits": ["只有出现明显的新倾向时才写，格式：倾向|依据事件；没有就空数组"]
}}

已有的长期倾向（不要重复）：{json.dumps(old_traits, ensure_ascii=False)}
铁律：只能从上面两段材料里推断，禁止编造没发生的事；new_traits 最多 1 条，宁缺毋滥。"""

body = json.dumps({"model": "deepseek-chat", "messages": [{"role": "user", "content": prompt}],
                   "temperature": 0.5, "max_tokens": 500}).encode()
req = urllib.request.Request(API, data=body,
    headers={"Content-Type": "application/json", "Authorization": "Bearer " + KEY})
out = json.load(urllib.request.urlopen(req, timeout=90))["choices"][0]["message"]["content"]
m = re.search(r"\{.*\}", out, re.S)
data = json.loads(m.group(0)) if m else {"recent": "", "mood": "", "new_traits": []}

traits = old_traits[:]
for t in (data.get("new_traits") or [])[:1]:
    if t and t not in traits:
        traits.append(t)
traits = traits[-6:]

if not (data.get("recent") or "").strip():
    print("反思为空，保留旧状态"); raise SystemExit(0)
state = {"recent": data.get("recent", ""), "mood": data.get("mood", ""),
         "traits": traits, "updated": datetime.datetime.now().strftime("%Y-%m-%d %H:%M")}
json.dump(state, open(STATE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(state, ensure_ascii=False, indent=1))
