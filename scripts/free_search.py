"""
免费 Web 搜索 — Hermes 零配置搜索后端 (中国版)
=================================================
用法：
  python free_search.py "搜索关键词"
  python free_search.py "搜索" --count 5 --json

后端：
  1. Bing 中文搜索（优先，直链 URL + 摘要）
  2. 百度网页搜索（备用）

输出格式（兼容 Claude Code WebSearch）：
  Web search results for query: "..."
  - [标题](URL)
    摘要文本...

不做的事：
  - 不需要 API Key
  - 不记录日志
  - 不缓存
"""
import sys
import json
import urllib.request
import urllib.parse
import re
import html

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml",
    "Accept-Language": "zh-CN,zh;q=0.9",
}

def search_baidu(query: str, count: int = 10) -> list[dict]:
    """百度网页搜索 HTML 抓取"""
    url = f"https://www.baidu.com/s?wd={urllib.parse.quote(query)}&rn={count}"
    req = urllib.request.Request(url, headers=HEADERS)
    
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
    except Exception:
        return []
    
    results = []
    pattern1 = re.findall(
        r'<h3[^>]*class="[^"]*t[^"]*"[^>]*>.*?<a[^>]*href="([^"]*)"[^>]*>(.*?)</a>',
        raw, re.DOTALL
    )
    abstracts = re.findall(
        r'<(?:div|span)[^>]*class="[^"]*(?:c-abstract|content-right)[^"]*"[^>]*>(.*?)</(?:div|span)>',
        raw, re.DOTALL
    )
    
    for i, (href, title_raw) in enumerate(pattern1[:count]):
        title = re.sub(r'<[^>]+>', '', title_raw).strip()
        title = html.unescape(title)
        if not title:
            continue
        snippet = abstracts[i] if i < len(abstracts) else ""
        snippet = re.sub(r'<[^>]+>', '', snippet).strip()
        snippet = html.unescape(snippet)
        results.append({"title": title, "url": href, "snippet": snippet})
    
    if not results:
        links = re.findall(r'<a[^>]*href="(https?://[^"]*)"[^>]*>(.*?)</a>', raw, re.DOTALL)
        for href, title_raw in links[:count]:
            title = re.sub(r'<[^>]+>', '', title_raw).strip()
            title = html.unescape(title)
            if title and len(title) > 3 and "百度" not in title and "登录" not in title:
                results.append({"title": title, "url": href, "snippet": ""})
    
    return results

def search_bing(query: str, count: int = 10) -> list[dict]:
    """Bing 搜索 HTML 抓取（国内可用，直链）"""
    url = f"https://cn.bing.com/search?q={urllib.parse.quote(query)}&count={count}"
    req = urllib.request.Request(url, headers=HEADERS)
    
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
    except Exception:
        return []
    
    results = []
    blocks = re.split(r'<li[^>]*class="[^"]*b_algo[^"]*"', raw)
    for block in blocks[1:count+1]:
        h2_match = re.search(r'<h2[^>]*>(.*?)</h2>', block, re.DOTALL)
        if not h2_match:
            continue
        h2_content = h2_match.group(1)
        link_match = re.search(r'<a[^>]*href="([^"]*)"[^>]*>(.*?)</a>', h2_content, re.DOTALL)
        if not link_match:
            continue
        href = link_match.group(1)
        title = re.sub(r'<[^>]+>', '', link_match.group(2)).strip()
        title = html.unescape(title)
        
        snippet_match = re.search(
            r'<(?:p|div)[^>]*class="[^"]*b_(?:caption|lineclamp|snippet|algoSlug)[^"]*"[^>]*>(.*?)</(?:p|div)>',
            block, re.DOTALL
        )
        snippet = ""
        if snippet_match:
            snippet = re.sub(r'<[^>]+>', '', snippet_match.group(1)).strip()
            snippet = html.unescape(snippet)
        
        if title and href.startswith("http"):
            results.append({"title": title, "url": href, "snippet": snippet})
    
    return results

def format_text(results: list[dict], query: str) -> str:
    if not results:
        return f'Web search results for query: "{query}"\n\nNo results found.'
    
    lines = [f'Web search results for query: "{query}"', ""]
    for r in results:
        lines.append(f'- [{r["title"]}]({r["url"]})')
        if r.get("snippet"):
            lines.append(f'  {r["snippet"][:200]}')
    return "\n".join(lines)

def main():
    if len(sys.argv) < 2:
        print("Usage: python free_search.py <query> [--count N] [--json]", file=sys.stderr)
        sys.exit(1)
    
    query = sys.argv[1]
    count = 10
    json_output = False
    
    args = sys.argv[2:]
    i = 0
    while i < len(args):
        if args[i] == "--count" and i + 1 < len(args):
            count = int(args[i + 1])
            i += 2
        elif args[i] == "--json":
            json_output = True
            i += 1
        else:
            i += 1
    
    # Bing 优先（直链），百度备用
    results = search_bing(query, count)
    if not results:
        results = search_baidu(query, count)
    
    if json_output:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        print(format_text(results, query))

if __name__ == "__main__":
    main()
