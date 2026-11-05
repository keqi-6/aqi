# plugins/astrbot_plugin_persona_live/main.py

> `plugins.astrbot_plugin_persona_live.main` · 958 行 · 状态 entry · 最后提交 2026-10-30 09:34

活体人格层：注入近况/心境/长期倾向；并支持一句话让她去江湖走走。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 27 | `_has_image` | `(event)` | — | — | plugins/astrbot_plugin_persona_live/main.py:128 PersonaLive.inject, plugins/astrbot_plugin_persona_live/main.py:433 PersonaLive.record_msg | internal |
| 80 | `group_style` | `(n)` | 群友说话节奏/口癖/样例（来自 aqi.social.group_style，跨会话）。 | mud/aqi/social/group_style.py:76 block | — | internal |
| 89 | `pick_sections` | `(msg, d, live_s, rel_s)` | 按这一轮对方说的话，只取相关的几段来拼——不是每轮全塞。 | mud/aqi/memory/memories.py:14 recall | plugins/astrbot_plugin_persona_live/main.py:128 PersonaLive.inject | internal |
| 123 | `PersonaLive.__init__` | `(self, context, config)` | — | — | — | ? |
| 128 | `PersonaLive.inject` | `(self, event, req)` | — | mud/aqi/mind/selfstate.py:235 tick, mud/aqi/mind/selfstate.py:96 body_view, mud/aqi/mind/selfstate.py:356 brief, mud/aqi/social/people.py:21 get, mud/aqi/core/worlds.py:87 context_with_body, mud/aqi/social/qq_context.py:148 selfview_brief, mud/aqi/mind/selfstate.py:353 load, mud/aqi/social/qq_surface_shadow.py:86 snapshot | — | hook |
| 428 | `PersonaLive.group_live` | `(self, event)` | 接话时机交给 AngelHeart（两态+巡检）；这里不再自己判断，避免两套抢话。 | — | — | hook |
| 433 | `PersonaLive.record_msg` | `(self, event)` | — | mud/wake.py:17 request, mud/aqi/social/qq_scopes.py:40 ensure_for_event, mud/bus.py:11 conversation_key, plugins/astrbot_plugin_persona_live/main.py:27 _has_image, mud/bus.py:51 push, mud/bus.py:18 qq_tags, mud/aqi/social/qq_mind.py:53 ingest, mud/aqi/social/mindreading.py:27 read | — | hook |
| 545 | `PersonaLive._send_group_segments` | `(self, event, segments)` | P2c：只主动发送前 N-1 段，末段交回 AstrBot 正常发送并清标志。 | mud/bus.py:51 push, mud/bus.py:34 qq_out_tags, mud/aqi/social/qq_surface_shadow.py:69 observe_record, mud/aqi/social/qq_outbox.py:13 deliver | plugins/astrbot_plugin_persona_live/main.py:580 PersonaLive.fix_period | internal |
| 560 | `_send_seg` | `(text)` | — | — | — | internal |
| 580 | `PersonaLive.fix_period` | `(self, event, resp)` | 句末去句号；顺手记录端到端延迟。 | mud/aqi/social/safety.py:28 redact, mud/aqi/mind/worldguard.py:4 boundary_check, mud/aqi/mind/surface.py:34 note, mud/aqi/mind/surface.py:20 rewrite_ok, mud/aqi/mind/surface.py:8 asking_group_for_directions, mud/aqi/social/humanize.py:34 score, mud/aqi/social/humanize.py:37 clean, mud/aqi/social/latency.py:4 should_rewrite | — | hook |
| 764 | `PersonaLive.capture_intent` | `(self, event, resp)` | 她答应要出门/去某处时，把意图写进 MUD 管线。 | mud/bus.py:51 push, mud/bus.py:34 qq_out_tags, mud/aqi/social/qq_surface_shadow.py:69 observe_record, mud/bus.py:11 conversation_key, mud/bus.py:62 recent, mud/aqi/social/people.py:31 display, mud/aqi/memory/judge.py:165 reflect_chat_async, mud/aqi/mind/workspace.py:146 release | — | hook |
| 847 | `_reflect` | `(t)` | — | — | — | internal |
| 864 | `PersonaLive.self_report` | `(self, event)` | — | mud/aqi/memory/selfmodel.py:59 report | — | hook |
| 880 | `PersonaLive.self_note` | `(self, event, text)` | — | mud/aqi/memory/selfmodel.py:28 add | — | hook |
| 891 | `PersonaLive.forget` | `(self, event, text)` | 她说记住的事可以忘掉。 | mud/aqi/core/store.py:115 query, mud/aqi/core/store.py:225 invalidate | — | hook |
| 912 | `PersonaLive.wander` | `(self, event)` | 让她自己去江湖走几步（同一时间只允许一个进程）。 | — | — | hook |
| 932 | `run` | `()` | — | — | — | prod |

## import

- `asyncio`   (L2)
- `json`   (L2)
- `os`   (L2)
- `subprocess`   (L2)
- `threading`   (L2)
- `time`   (L2)
- `astrbot.api` logger  (L4)
- `astrbot.api.event` AstrMessageEvent  (L5)
- `astrbot.api.event` filter  (L5)
- `astrbot.api.provider` ProviderRequest  (L6)
- `astrbot.api.star` Context  (L7)
- `astrbot.api.star` Star  (L7)
- `sys`   (L8)
- `aqi.core` llmcfg  (L42)
- `aqi.core` deploy  (L15)
- `aqi.social` group_style  (L83)
- `aqi.memory` memories  (L99)
- `sys`   (L436)
- `wake`   (L438)
- `bus`   (L443)
- `aqi.social` people  (L444)
- `astrbot.api.event` MessageChain  (L548)
- `astrbot.api.message_components` Plain  (L549)
- `bus`   (L550)
- `aqi.social` qq_outbox  (L551)
- `aqi.social` qq_surface_shadow  (L552)
- `aqi.mind` objectives  (L842)
- `sys`   (L866)
- `selfmodel`   (L868)
- `json`   (L868)
- `sys`   (L882)
- `aqi.memory` selfmodel  (L884)
- `sys`   (L894)
- `aqi.core` store  (L896)
- `fcntl`   (L922)
- `aqi.mind` selfstate  (L141)
- `aqi.social` people  (L165)
- `aqi.social` chat_memory  (L177)
- `aqi.social` safety  (L225)
- `aqi.social` qq_context  (L253)
- `bus`   (L259)
- `aqi.social` qq_context  (L260)
- `aqi.social` qq_context  (L276)
- `aqi.social` qq_context  (L305)
- `aqi.mind` autonomy  (L331)
- `sys`   (L351)
- `aqi.social` affect  (L353)
- `aqi.memory` selfmodel  (L371)
- `aqi.mind` evidence  (L409)
- `aqi.social` qq_scopes  (L452)
- `aqi.social` mindreading  (L487)
- `aqi.social` practices  (L494)
- `aqi.social` qq_surface_shadow  (L509)
- `aqi.social` qq_policy  (L524)
- `aqi.core` runtime  (L529)
- `aqi.social` qq_mind  (L536)
- `aqi.social` safety  (L601)
- `aqi.mind` worldguard  (L606)
- `aqi.mind` surface  (L607)
- `aqi.social` humanize  (L646)
- `aqi.social` latency  (L649)
- `aqi.social` output  (L711)
- `aqi.mind` surface  (L721)
- `aqi.social` qq_delivery  (L726)
- `bus`   (L727)
- `bus`   (L771)
- `aqi.memory` selfmodel  (L846)
- `aqi.core` worlds  (L187)
- `aqi.mind` selfstate  (L202)
- `aqi.social` qq_context  (L203)
- `aqi.social` qq_prompt  (L217)
- `aqi.social` qq_surface_shadow  (L218)
- `aqi.social` qq_context  (L233)
- `aqi.social` qq_context  (L244)
- `aqi.social` qq_context  (L292)
- `aqi.social` research  (L322)
- `bus`   (L343)
- `aqi.social` ambient  (L344)
- `aqi.core` llmcfg  (L616)
- `aqi.mind` surface  (L617)
- `aqi.core` llmcfg  (L651)
- `aqi.social` qq_decide  (L681)
- `bus`   (L691)
- `aqi.social` qq_delivery  (L692)
- `aqi.social` qq_split  (L749)
- `aqi.social` qq_surface_shadow  (L780)
- `aqi.memory` judge  (L804)
- `aqi.mind` workspace  (L810)
- `aqi.core` runtime  (L815)
- `aqi.social` qq_mind  (L822)
- `threading`   (L828)
- `aqi.social` commitments  (L829)
- `aqi.social` qq_mind  (L480)
- `json`   (L591)
- `aqi.social` style  (L654)
- `aqi.social` people  (L792)
- `aqi.memory` selfmodel  (L849)