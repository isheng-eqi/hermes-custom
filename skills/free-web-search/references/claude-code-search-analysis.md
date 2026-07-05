# Claude Code vs Hermes：Web 搜索架构对比

> 2026-07-06 逆向分析记录

## Claude Code WebSearch

### 端点

```
POST https://api.anthropic.com/v1/code/sessions/{sessionId}/worker/web-search
```

- 搜索在 Anthropic 服务端执行（Cloud Worker），不是在 claude.exe 本地
- 端点 URL 硬编码在二进制中，不受 `ANTHROPIC_BASE_URL` 影响
- 即使 LLM 调用走 DeepSeek 代理，搜索请求仍然直连 `api.anthropic.com`
- 依赖 Claude Code 的 session 认证（OAuth/API Key 体系），无法直接复用

### 工具接口（来自 `sdk-tools.d.ts` 第 710-723 行）

```
输入：{
  query: string;
  allowed_domains?: string[];
  blocked_domains?: string[];
}

输出：{
  query: string;
  results: (string | { tool_use_id, content: [{title, url}] })[];
  durationSeconds: number;
  searchCount?: number;
}
```

### 二进制位置

- 文件：`npm/node_modules/@anthropic-ai/claude-code/bin/claude.exe`（216MB PE32+）
- 编译方式：Bun v1.4.0 standalone
- 提取方法：Python `re.finditer` + base64 解码 + URL 正则（`strings` 命令无法提取 Bun 压缩后的字符串）

### 关键发现

- 二进制中 `links:` 模式匹配到的 URL 超过 150 个，
  大部分是 JSC 内部调试符号而非搜索相关
- 搜索端点 URL 出现在 base64 解码后的字符串中
- 工具定义在 npm 包的 `sdk-tools.d.ts`（未编译部分），
  不需要逆向二进制即可获取接口格式

## Hermes 内置 web_search

### 后端（通过环境变量配置）

| 变量 | 后端 | 免费额度 |
|------|------|----------|
| `TAVILY_API_KEY` | Tavily | 1000/月 |
| `BRAVE_SEARCH_API_KEY` | Brave | 2000/月 |
| `EXA_API_KEY` | Exa | 无免费 |
| `FIRECRAWL_API_KEY` | Firecrawl | 无免费 |

### 局限

- 全部需要 API Key，无内置免费后端
- Tavily 网站在中国大陆被墙，注册需代理
- 配置入口：`hermes config set web_search.tavily_api_key "xxx"` 
  或直接在 `config.yaml` 中设置对应环境变量

## free-web-search Skill（本次创建的替代方案）

```
后端：Bing (cn.bing.com) → 百度 (www.baidu.com) fallback
方式：HTML 抓取 + 正则解析
费用：完全免费，不需要任何 Key
```

详见同目录 `scripts/free_search.py`。

### 优缺点

**优点：** 零配置、免费、国内直连、中文搜索质量好（百度）

**缺点：**
- HTML 结构变化会导致失效（维护成本）
- 速度慢于 API（需下载完整页面）
- 有反爬风险（高频调用可能被限制）
- 结果不如 Tavily 结构化（无相关性评分）
