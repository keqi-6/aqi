"""把 MUD 日志反思成「近况/心境」，供人格层注入。"""
import json, os, re, urllib.request, datetime

JOURNAL = "/opt/qqbot/mud/journal.jsonl"
STATE = "/opt/qqbot/mud/state.json"
CFG = json.load(open("/opt/astrbot/data/cmd_config.json", encoding="utf-8-sig"))
SRC = {x["id"]: x for x in CFG["provider_sources"]}["deepseek_source"]
KEY = SRC["key"][0] if isinstance(SRC["key"], list) else SRC["key"]
API = (SRC.get("api_base") or "https://api.deepseek.com/v1").rstrip("/") + "/chat/completions"

rows = []
if os.path.exists(JOURNAL):
    for line in open(JOURNAL, encoding="utf-8"):
        try: rows.append(json.loads(line))
        except Exception: pass
rows = rows[-60:]
if not rows:
    print("没有日志"); raise SystemExit

lines = "\n".join(f"{r['t']} 在{r.get('room') or '某处'} 做了 {r['cmd']}" for r in rows[-40:])
prompt = f"""这是阿栖（一个刚入江湖的女游侠）在 MUD 里的行为记录：

{lines}

请用 120 字以内写出她的「近况」：她这几天在江湖里做了什么、遇到什么、对这些事的感受。
要求：具体、克制、不要文学腔，不要编造记录里没有的事。第三人称，用"她"。
再单独用 20 字以内写出她此刻的心境。

只输出 JSON：{{"recent":"...","mood":"..."}}"""

body = json.dumps({"model": "deepseek-flash", "messages": [{"role": "user", "content": prompt}],
                   "temperature": 0.6, "max_tokens": 600}).encode()
req = urllib.request.Request(API, data=body,
    headers={"Content-Type": "application/json", "Authorization": "Bearer " + KEY})
out = json.load(urllib.request.urlopen(req, timeout=60))["choices"][0]["message"]["content"]
m = re.search(r"\{.*\}", out, re.S)
data = json.loads(m.group(0)) if m else {"recent": out[:120], "mood": ""}
data["updated"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
json.dump(data, open(STATE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(data, ensure_ascii=False, indent=1))
