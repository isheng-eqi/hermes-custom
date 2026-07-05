---
name: free-web-search
description: 免费 Web 搜索 — 零配置，从百度/Bing 抓取搜索结果，不需要任何 API Key。当 agent 需要搜索网页、查找最新信息时使用。
category: tools
---

# 免费 Web 搜索

## 概述

通过 Python 脚本从百度/Bing HTML 页面抓取搜索结果。**完全免费、零配置、不需要任何 API Key。**

后端优先级：Bing → 百度（自动 fallback）

## 用法

### 直接调用脚本

```bash
python $HERMES_SCRIPTS/free_search.py "搜索关键词"
python $HERMES_SCRIPTS/free_search.py "搜索关键词" --count 5 --json
```

其中 `$HERMES_SCRIPTS` = `~/AppData/Local/hermes/scripts/`（Windows）。

### 作为终端命令运行

```bash
python ~/AppData/Local/hermes/scripts/free_search.py "今天的AI新闻"
```

## 输出格式

### 文本（默认）

```
Web search results for query: "关键词"
- [标题1](URL1)
  摘要文本...
- [标题2](URL2)
  摘要文本...
```

### JSON (`--json`)

```json
[{"title": "...", "url": "https://...", "snippet": "..."}]
```

## 参数

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `query` | 搜索关键词（必需，位置参数1） | — |
| `--count N` | 返回结果数量 | 10 |
| `--json` | JSON 格式输出 | 文本格式 |

## 实现细节

- 百度搜索：从 `www.baidu.com/s?wd=` HTML 解析 `<h3 class="t">` 中的标题链接和 `<div class="c-abstract">` 摘要
- Bing 搜索：从 `cn.bing.com/search?q=` HTML 解析 `<li class="b_algo">` 块中的标题链接和摘要
- 百度 URL 为跳转链接（`baidu.com/link?url=...`），Bing 提供直链
- 没有网络权限要求，不需要代理，不需要 API 密钥

## 参考

- `references/claude-code-search-analysis.md` — Claude Code vs Hermes 搜索架构完整对比 + 逆向记录

## 触发条件

当 Hermes Agent 需要搜索网页信息时，直接运行此脚本获取结果。
