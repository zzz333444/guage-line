# guage-line 测活报告

- 生成时间：2026-12-20 22:04:40 +0000
- 运行环境：Linux 7.0.0-1024-azure / Python 3.12.16 @ runnervmee2he
- 参数：timeout=10.0s / retries=3 / workers=16 / sort=group / annotate=existing / apply=False
- 去重后实际探测 URL：622 个，耗时 97.7s

## 总览

| 文件 | 站点 | 正常 | 被拦 | 5xx | 404/410 | 超时 | 连不上 | 不可测 | 中位延迟 | P90 | 改名 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2X-TVBox线路.json | 23 | 22 | 0 | 0 | 1 | 0 | 0 | 0 | 469.7 | 1127.6 | 0 |
| guage-hamo.json | 433 | 427 | 1 | 3 | 0 | 0 | 2 | 0 | 161.0 | 230.8 | 9 |
| guage-hawk.json | 433 | 427 | 1 | 3 | 0 | 0 | 2 | 0 | 161.0 | 230.8 | 9 |
| 呱哥线路-hawk.json | 433 | 427 | 1 | 3 | 0 | 0 | 2 | 0 | 161.0 | 230.8 | 9 |
| 呱哥线路.json | 719 | 652 | 7 | 5 | 0 | 4 | 15 | 40 | 169.0 | 504.1 | 31 |
| **合计** | 2041 | 1955 | 10 | 14 | 1 | 4 | 21 | 40 | | | 58 |

> 「被拦」「5xx」算在线（服务器有响应，多半是反爬/地域限制），不删不改名；
> 「404/410」和「超时 / DNS / 拒绝」列在失效报告里，默认保留不删，只在你要求时剔除。

## 2X-TVBox线路.json

- 站点 23，保留 23，剔除 0，改写名字 0
- 最快：黄色仓库 157ms，红楼资源 166ms，jkun资源 171ms，玉兔资源 197ms，火速资源 201ms
- 最慢：奥斯卡资源 1157ms，星夜资源站 1144ms，乐播资源 1128ms，奶香香资源 989ms，鲨鱼资源网 979ms

失效 / 连不上（1 个，最多列 40）：

| 站点 | 原因 | 接口 |
| --- | --- | --- |
| 免费资源站 | 疑似失效(404/410，重试仍失败) | `https://yuanlib.com/api.php/provide/vod/` |

## guage-hamo.json

- 站点 433，保留 433，剔除 0，改写名字 9
- 最快：☁云霄丨华数丨影视 65ms，📺哔哩┃点播 72ms，💥永乐视频修复💥 112ms，💥嘀嗒影视💥 116ms，🎼网易云｜音乐🎼 119ms
- 最慢：💝分享云集 4004ms，💖分享努努 3962ms，💝分享皮皮 1488ms，🍎红果丨短剧爽看 1437ms，我的哔哩 1068ms

失效 / 连不上（2 个，最多列 40）：

| 站点 | 原因 | 接口 |
| --- | --- | --- |
| 🦋 4K影院.py | DNS 失败 | `https://ghfast.top/https://raw.githubusercontent.com/GodLike631/Ly_live/refs/heads/main/datas/4k.py` |
| 🥇嗷嗚金牌✨ | DNS 失败 | `https://gh.halonice.com/https://github.com/franksun1211/TXT/raw/main/TVbox/VS194-SU147/drpy_js/金牌.py` |

## guage-hawk.json

- 站点 433，保留 433，剔除 0，改写名字 9
- 最快：☁云霄丨华数丨影视 65ms，📺哔哩┃点播 72ms，💥永乐视频修复💥 112ms，💥嘀嗒影视💥 116ms，🎼网易云｜音乐🎼 119ms
- 最慢：💝分享云集 4004ms，💖分享努努 3962ms，💝分享皮皮 1488ms，🍎红果丨短剧爽看 1437ms，我的哔哩 1068ms

失效 / 连不上（2 个，最多列 40）：

| 站点 | 原因 | 接口 |
| --- | --- | --- |
| 🥇嗷嗚金牌✨ | DNS 失败 | `https://gh.halonice.com/https://github.com/franksun1211/TXT/raw/main/TVbox/VS194-SU147/drpy_js/金牌.py` |
| 🦋 4K影院.py | DNS 失败 | `https://ghfast.top/https://raw.githubusercontent.com/GodLike631/Ly_live/refs/heads/main/datas/4k.py` |

## 呱哥线路-hawk.json

- 站点 433，保留 433，剔除 0，改写名字 9
- 最快：☁云霄丨华数丨影视 65ms，📺哔哩┃点播 72ms，💥永乐视频修复💥 112ms，💥嘀嗒影视💥 116ms，🎼网易云｜音乐🎼 119ms
- 最慢：💝分享云集 4004ms，💖分享努努 3962ms，💝分享皮皮 1488ms，🍎红果丨短剧爽看 1437ms，我的哔哩 1068ms

失效 / 连不上（2 个，最多列 40）：

| 站点 | 原因 | 接口 |
| --- | --- | --- |
| 🥇嗷嗚金牌✨ | DNS 失败 | `https://gh.halonice.com/https://github.com/franksun1211/TXT/raw/main/TVbox/VS194-SU147/drpy_js/金牌.py` |
| 🦋 4K影院.py | DNS 失败 | `https://ghfast.top/https://raw.githubusercontent.com/GodLike631/Ly_live/refs/heads/main/datas/4k.py` |

## 呱哥线路.json

- 站点 719，保留 719，剔除 0，改写名字 31
- 最快：☁云霄丨华数丨影视 65ms，📺哔哩┃点播 72ms，[73ms|直播] 路漫漫 73ms，天神别腾讯 73ms，天神别芒果 73ms
- 最慢：💝分享云集 4004ms，💖分享努努 3962ms，62-秒播 2116ms，[1849ms|5] 非凡影视 1849ms，👭人人2👭 1796ms

失效 / 连不上（15 个，最多列 40）：

| 站点 | 原因 | 接口 |
| --- | --- | --- |
| [590ms|5] 豆瓣影视 | DNS 失败 | `https://caiji.dbzy5.com/api.php/provide/vod/from/dbm3u8/at/xml/` |
| [322ms|我的] 豆瓣采集2 | DNS 失败 | `https://caiji.dbzy5.com/api.php/provide/vod/from/dbm3u8/at/json/` |
| 🎫官采┃[采集] | DNS 失败 | `https://cj.jusj.top/api.php/provide/vod/?ac=list` |
| 🍀都司资源 | DNS 失败 | `http://y.ds05.cn/zyapi.php` |
| 💻电视直播 | DNS 失败 | `https://gh.halonice.com/https://github.com/c120487/00/raw/main/api/直播转点播.js` |
| 儿童┃启蒙 | DNS 失败 | `https://ghp.ci/raw.githubusercontent.com/fantaiying7/EXT/refs/heads/main/drpy2.min.js` |
| 🥇嗷嗚金牌✨ | DNS 失败 | `https://gh.halonice.com/https://github.com/franksun1211/TXT/raw/main/TVbox/VS194-SU147/drpy_js/金牌.py` |
| 嗷呜剧(坏了) | DNS 失败 | `https://newtv.ggff.net/jubaba?token=fhJadO1R` |
| 🦋 4K影院.py | DNS 失败 | `https://ghfast.top/https://raw.githubusercontent.com/GodLike631/Ly_live/refs/heads/main/datas/4k.py` |
| 👭玩偶聚合👭 | 拒绝连接 | `http://101.42.104.195:7123/api/tvbox/source/2050160339265261568?token=OLFNw46CpJpG9fP2Y2zBW0tvbcLJ9Si2` |
| 日出|自定 | 超时 | `http://64.90.4.187:25252/仅供测试/lib/drpy2.min.js` |
| 落日|自定 | 超时 | `http://64.90.4.187:25252/仅供测试/lib/drpy2.min.js` |
| 晚霞|自定 | 超时 | `http://64.90.4.187:25252/仅供测试/lib/drpy2.min.js` |
| 朝阳|自定 | 超时 | `http://64.90.4.187:25252/仅供测试/lib/drpy2.min.js` |
| Clun📚在线·茅台 | 采集 | TLS 证书错误 | `https://mtzy.me/api.php/provide/vod/` |
