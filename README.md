# Hermes 定制版

> 基于 Hermes Agent 的个人定制，包含自建 Skill、工具脚本和配置优化。

## 新增内容

### Skills

#### `free-web-search` — 免费 Web 搜索

为 Hermes 添加零配置 Web 搜索能力，无需注册任何 API Key。

| 文件 | 说明 |
|------|------|
| `skills/free-web-search/SKILL.md` | Skill 定义 |
| `skills/free-web-search/scripts/free_search.py` | 搜索脚本（Bing + 百度 HTML 抓取） |
| `skills/free-web-search/references/claude-code-search-analysis.md` | Claude Code vs Hermes 搜索架构逆向分析 |

**实现原理：**
- 后端优先级：Bing（直链 + 摘要）→ 百度（备用）
- 从搜索引擎 HTML 页面直接抓取解析，不需要 API Key
- 输出格式兼容 Claude Code WebSearch（Markdown 链接格式）

**为什么不用 Hermes 内置的 `web_search`：**
- 内置工具依赖 Tavily/Brave/Exa 等第三方 API，全部需要注册 Key
- Tavily 官网在中国大陆被墙
- `free-web-search` 零配置、国内直连、完全免费

### Scripts

#### `free_search.py` — 命令行搜索工具

可直接从终端调用：

```bash
python free_search.py "搜索关键词"           # 文本输出
python free_search.py "搜索" --count 5 --json # JSON 输出
```

### Resume

| 文件 | 说明 |
|------|------|
| `resume/王炳晟_优化版.html` | 优化版简历（Apple 风格排版） |

**相对原版的改动：**
- 新增「技术栈」独立板块（语言/框架/AI·LLM/逆向/工程/写作）
- 项目重新排序（Agent/LLM 核心项目打头阵）
- 文章精选为 6 篇代表作 + Hermes 系列 7 篇
- Claude Code 项目描述"去除内置木马"→"关闭远程注入通道"

## 目录结构

```
hermes-custom/
├── README.md
├── skills/
│   └── free-web-search/
│       ├── SKILL.md
│       ├── scripts/
│       │   └── free_search.py
│       └── references/
│           └── claude-code-search-analysis.md
├── scripts/
│   └── free_search.py
└── resume/
    └── 王炳晟_优化版.html
```
