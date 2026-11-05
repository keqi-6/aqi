# plugins/astrbot_plugin_deepseek_search/deepseek_api.py

> `plugins.astrbot_plugin_deepseek_search.deepseek_api` · 437 行 · 状态 live · 最后提交 2026-10-27 03:44

DeepSeek 官方 Search / Fetch 接口客户端。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 57 | `DeepSeekSearchError.__init__` | `(self, message)` | — | — | — | ? |
| 73 | `DeepSeekSearchError.user_message` | `(self)` | 给用户/模型看的单行说明。 | — | — | prod |
| 86 | `DeepSeekSearchError.retryable` | `(self)` | — | — | — | prod |
| 94 | `validate_query` | `(query)` | 校验 query：1~128 个 Unicode 字符，且不能全为空白。 | — | plugins/astrbot_plugin_deepseek_search/main.py:207 DeepSeekSearchPlugin._do_search, plugins/astrbot_plugin_deepseek_search/deepseek_api.py:371 DeepSeekSearchClient.search | prod |
| 107 | `normalize_count` | `(count)` | 把 count 收敛到官方的 1~50。 | — | plugins/astrbot_plugin_deepseek_search/deepseek_api.py:371 DeepSeekSearchClient.search | internal |
| 116 | `validate_url` | `(url)` | 校验 url：必须是含 host 的 http/https URL，且不能带用户名密码。 | — | plugins/astrbot_plugin_deepseek_search/deepseek_api.py:402 DeepSeekSearchClient.fetch | internal |
| 134 | `_split_terms` | `(value)` | — | — | plugins/astrbot_plugin_deepseek_search/deepseek_api.py:140 build_query | internal |
| 140 | `build_query` | `(query)` | 把结构化筛选条件拼成官方支持的 query 运算符。 | plugins/astrbot_plugin_deepseek_search/deepseek_api.py:134 _split_terms | plugins/astrbot_plugin_deepseek_search/main.py:207 DeepSeekSearchPlugin._do_search | prod |
| 178 | `filter_results` | `(results, min_rerank_score)` | 按 rerank_score 过滤低质量结果。 | — | plugins/astrbot_plugin_deepseek_search/main.py:207 DeepSeekSearchPlugin._do_search | prod |
| 201 | `normalize_result` | `(item, index)` | 把官方返回项整理成给模型/前端用的稳定结构。 | — | plugins/astrbot_plugin_deepseek_search/main.py:207 DeepSeekSearchPlugin._do_search | prod |
| 219 | `format_results_for_llm` | `(results)` | 输出给 LLM 的 JSON 文本（带可引用 index）。 | — | plugins/astrbot_plugin_deepseek_search/main.py:377 DeepSeekSearchPlugin.tool_web_search | prod |
| 264 | `DeepSeekSearchClient.__init__` | `(self, api_key)` | — | — | — | ? |
| 281 | `DeepSeekSearchClient._get_session` | `(self)` | — | — | plugins/astrbot_plugin_deepseek_search/deepseek_api.py:304 DeepSeekSearchClient._post | prod |
| 290 | `DeepSeekSearchClient.close` | `(self)` | — | plugins/astrbot_plugin_deepseek_search/deepseek_api.py:290 DeepSeekSearchClient.close | plugins/astrbot_plugin_deepseek_search/deepseek_api.py:290 DeepSeekSearchClient.close | prod |
| 296 | `DeepSeekSearchClient._headers` | `(self)` | — | — | plugins/astrbot_plugin_deepseek_search/deepseek_api.py:304 DeepSeekSearchClient._post | internal |
| 304 | `DeepSeekSearchClient._post` | `(self, path, payload)` | — | plugins/astrbot_plugin_deepseek_search/deepseek_api.py:281 DeepSeekSearchClient._get_session, plugins/astrbot_plugin_deepseek_search/deepseek_api.py:296 DeepSeekSearchClient._headers, plugins/astrbot_plugin_deepseek_search/deepseek_api.py:416 _parse_error, plugins/astrbot_plugin_deepseek_search/deepseek_api.py:412 _backoff | plugins/astrbot_plugin_deepseek_search/deepseek_api.py:371 DeepSeekSearchClient.search, plugins/astrbot_plugin_deepseek_search/deepseek_api.py:402 DeepSeekSearchClient.fetch | internal |
| 371 | `DeepSeekSearchClient.search` | `(self, query)` | 调用 Search 接口，返回官方 results 列表。 | plugins/astrbot_plugin_deepseek_search/deepseek_api.py:94 validate_query, plugins/astrbot_plugin_deepseek_search/deepseek_api.py:107 normalize_count, plugins/astrbot_plugin_deepseek_search/deepseek_api.py:304 DeepSeekSearchClient._post | — | prod |
| 402 | `DeepSeekSearchClient.fetch` | `(self, url)` | 调用 Fetch 接口，返回 {title, content}。 | plugins/astrbot_plugin_deepseek_search/deepseek_api.py:304 DeepSeekSearchClient._post, plugins/astrbot_plugin_deepseek_search/deepseek_api.py:116 validate_url | — | prod |
| 412 | `_backoff` | `(attempt)` | — | — | plugins/astrbot_plugin_deepseek_search/deepseek_api.py:304 DeepSeekSearchClient._post | internal |
| 416 | `_parse_error` | `(body)` | 解析官方 OpenAI 兼容错误体：{"error": {message, type, param, code}}。 | — | plugins/astrbot_plugin_deepseek_search/deepseek_api.py:304 DeepSeekSearchClient._post | internal |

## import

- `__future__` annotations  (L12)
- `asyncio`   (L14)
- `json`   (L15)
- `random`   (L16)
- `re`   (L17)
- `typing` Any  (L18)
- `aiohttp`   (L20)