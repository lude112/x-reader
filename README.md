# x-reader

免登录读 X（Twitter）单帖的小工具：不用 API Key、不用 Cookie、不用账号。

两条路兜底：
1. FxTwitter 公开接口 `api.fxtwitter.com`
2. X 官方 syndication 嵌入接口 `cdn.syndication.twimg.com`

适合给 AI Agent 当技能用：用户发 X 链接，先接口读，读不到再开浏览器，省时省弹窗。

## 用法

```bash
python3 scripts/read_x.py "https://x.com/user/status/1234567890"
python3 scripts/read_x.py 1234567890 --json
```

输出：作者、时间、全文、点赞/转发/评论/浏览数、媒体链接、引用帖。

## 说明

- 只读：不点赞、不转发、不回复、不关注。
- 删帖、私密帖读不到，会明确报错并提示改走浏览器。
- 第三方接口会看到你查询的帖子 ID，敏感内容慎用。
- 搜索与趋势不在范围内。

## 作为 Muse 技能

把 `SKILL.md` 与 `scripts/` 放进技能目录即可，技能说明见 [SKILL.md](SKILL.md)。

MIT License.
