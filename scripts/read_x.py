#!/usr/bin/env python3
"""免登录读 X 单帖：FxTwitter -> syndication 兜底。不用 cookie、不用账号。
用法: read_x.py <x链接或status id> [--json]"""
import json, re, sys, urllib.request

UA = {"User-Agent": "Mozilla/5.0 (compatible; x-reader/1.0)"}

def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)

def parse_id(s):
    m = re.search(r"status/(\d+)", s)
    return m.group(1) if m else (s if s.isdigit() else None)

def via_fxtwitter(tid):
    d = get(f"https://api.fxtwitter.com/status/{tid}")
    t = d.get("tweet") or {}
    if not t.get("text"):
        raise ValueError("fxtwitter empty")
    a = t.get("author") or {}
    return {
        "source": "fxtwitter",
        "author": a.get("name"), "handle": a.get("screen_name"),
        "created_at": t.get("created_at"), "text": t.get("text"),
        "likes": t.get("likes"), "reposts": t.get("retweets"),
        "replies": t.get("replies"), "views": t.get("views"),
        "url": t.get("url"),
        "media": [m.get("url") for m in (t.get("media") or {}).get("all", [])],
        "quote": (t.get("quote") or {}).get("text"),
    }

def via_syndication(tid):
    # X 官方嵌入接口，token 为公开算法生成的固定串可省略部分参数
    d = get(f"https://cdn.syndication.twimg.com/tweet-result?id={tid}&lang=zh-cn")
    if not d.get("text"):
        raise ValueError("syndication empty")
    u = d.get("user") or {}
    return {
        "source": "syndication",
        "author": u.get("name"), "handle": u.get("screen_name"),
        "created_at": d.get("created_at"), "text": d.get("text"),
        "likes": d.get("favorite_count"), "replies": d.get("conversation_count"),
        "url": f"https://x.com/{u.get('screen_name')}/status/{tid}",
        "media": [m.get("media_url_https") for m in d.get("mediaDetails", [])],
    }

def main():
    if len(sys.argv) < 2:
        print(__doc__); return 2
    tid = parse_id(sys.argv[1])
    if not tid:
        print("无法解析 status id"); return 2
    errors = []
    for fn in (via_fxtwitter, via_syndication):
        try:
            out = fn(tid)
            if "--json" in sys.argv:
                print(json.dumps(out, ensure_ascii=False, indent=2))
            else:
                print(f"[{out['source']}] {out['author']} (@{out['handle']}) {out['created_at']}")
                print(out["text"])
                print(f"赞{out.get('likes')} 转{out.get('reposts')} 评{out.get('replies')} 览{out.get('views')}")
                if out.get("media"): print("媒体:", *out["media"], sep="\n  ")
                if out.get("quote"): print("引用:", out["quote"])
                print(out.get("url"))
            return 0
        except Exception as e:
            errors.append(f"{fn.__name__}: {e}")
    print("两条接口都读不到，改走未登录浏览器。失败原因:", "; ".join(errors))
    return 1

if __name__ == "__main__":
    sys.exit(main())
