# free-web-search — Hermes 零配置 Web 搜索

> 从 Claude Code 逆向到 Hermes 落地：一个不需要 API Key 的搜索方案。

## 是什么

Hermes 内置的 `web_search` 依赖 Tavily/Brave 等第三方搜索 API，全部需要注册 Key。`free-web-search` 直接从搜索引擎 HTML 页面抓取结果，**零配置、零费用、国内直连**。

## 为什么会有这个 Skill

背景是 Hermes 的 `web_search` 一直报 401——没配 Tavily Key。为了搞清楚 Claude Code 为什么不需要 Key，逆向分析了它的二进制：

- 从 `claude.exe`（216MB PE32+ 二进制）提取搜索端点：`api.anthropic.com/v1/code/sessions/{id}/worker/web-search`
- 从 `sdk-tools.d.ts` 拿到完整的工具接口定义
- 结论：Claude Code 的搜索走 Anthropic 服务端 Cloud Worker，Key 绑在 session 认证体系里，本地没有

既然没法直接复用 Claude Code 的搜索，就自己造了一个——HTML 抓取 Bing（直链）和百度（中文），效果接近，完全免费。

详细分析见 `skills/free-web-search/references/claude-code-search-analysis.md`。

## 怎么用

```bash
# 终端直接调用
python scripts/free_search.py "AI Agent 最新进展"

# 指定数量 + JSON 输出
python scripts/free_search.py "Claude Code 架构" --count 5 --json
```

在 Hermes 对话中，Agent 会通过 `terminal` 工具直接运行此脚本获取搜索结果。

## 搜索后端

| 优先级 | 引擎 | 特点 |
|--------|------|------|
| 1 | Bing (cn.bing.com) | 直链 URL + 摘要 |
| 2 | 百度 (www.baidu.com) | 中文质量好，URL 为跳转链接 |

如果两个都失败，返回空结果。

## 目录结构

```
hermes-custom/
├── README.md
├── scripts/
│   └── free_search.py              ← 命令行搜索入口
└── skills/
    └── free-web-search/
        ├── SKILL.md                ← Hermes Skill 定义
        ├── scripts/
        │   └── free_search.py      ← Skill 内嵌脚本
        └── references/
            └── claude-code-search-analysis.md  ← 逆向分析文档
```

## 局限

不是 API，是 HTML 抓取——搜索引擎改页面结构就会失效。适合日常使用，不适合高频生产环境。需要稳定的话还是得配一个 Tavily Key（`hermes config set` 或 `export TAVILY_API_KEY=...`）。
