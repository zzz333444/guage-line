# guage-line 测活报告

- 生成时间：2026-12-07 00:53:13 +0000
- 运行环境：Linux 7.0.0-1020-azure / Python 3.12.16 @ runnervm5g69j
- 参数：timeout=10.0s / retries=3 / workers=16 / sort=group / annotate=existing / apply=False
- 去重后实际探测 URL：623 个，耗时 95.9s

## 总览

| 文件 | 站点 | 正常 | 被拦 | 5xx | 404/410 | 超时 | 连不上 | 不可测 | 中位延迟 | P90 | 改名 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2X-TVBox线路.json | 23 | 23 | 0 | 0 | 0 | 0 | 0 | 0 | 452.8 | 978.5 | 0 |
| guage-hamo.json | 434 | 428 | 1 | 3 | 1 | 0 | 1 | 0 | 149.2 | 274.3 | 9 |
| guage-hawk.json | 434 | 428 | 1 | 3 | 1 | 0 | 1 | 0 | 149.2 | 274.3 | 9 |
| 呱哥线路-hawk.json | 434 | 428 | 1 | 3 | 1 | 0 | 1 | 0 | 149.2 | 274.3 | 9 |
| 呱哥线路.json | 720 | 662 | 1 | 3 | 1 | 4 | 13 | 40 | 164.3 | 537.0 | 33 |
| **合计** | 2045 | 1969 | 4 | 12 | 4 | 4 | 16 | 40 | | | 60 |

> 「被拦」「5xx」算在线（服务器有响应，多半是反爬/地域限制），不删不改名；
> 「404/410」和「超时 / DNS / 拒绝」列在失效报告里，默认保留不删，只在你要求时剔除。

## 2X-TVBox线路.json

- 站点 23，保留 23，剔除 0，改写名字 0
- 最快：黄色仓库 194ms，玉兔资源 200ms，火速资源 202ms，jkun资源 219ms，红楼资源 248ms
- 最慢：乐播资源 1276ms，鲨鱼资源网 1005ms，番茄资源 978ms，精品x资源 864ms，番号资源 792ms

## guage-hamo.json

- 站点 434，保留 434，剔除 0，改写名字 9
- 最快：🌇｜哔哩｜直播 68ms，☁云霄丨栏目丨PY 92ms，☁云霄丨兄弟丨PY 93ms，雪落 104ms，🏠短剧┃搜1 104ms
- 最慢：💝分享皮皮 1417ms，🍎红果丨短剧爽看 1115ms，🦋 YOUTUBE[PY] 1064ms，我的哔哩 980ms，枫叶 910ms

失效 / 连不上（2 个，最多列 40）：

| 站点 | 原因 | 接口 |
| --- | --- | --- |
| 🥇嗷嗚金牌✨ | DNS 失败 | `https://gh.halonice.com/https://github.com/franksun1211/TXT/raw/main/TVbox/VS194-SU147/drpy_js/金牌.py` |
| [367ms|直播] ️​雷子 | 疑似失效(404/410，重试仍失败) | `https://pan.29o.cn/down.php/2897f8eeef055ff1cde206111571d8fd.py` |

## guage-hawk.json

- 站点 434，保留 434，剔除 0，改写名字 9
- 最快：🌇｜哔哩｜直播 68ms，☁云霄丨栏目丨PY 92ms，☁云霄丨兄弟丨PY 93ms，雪落 104ms，🏠短剧┃搜1 104ms
- 最慢：💝分享皮皮 1417ms，🍎红果丨短剧爽看 1115ms，🦋 YOUTUBE[PY] 1064ms，我的哔哩 980ms，枫叶 910ms

失效 / 连不上（2 个，最多列 40）：

| 站点 | 原因 | 接口 |
| --- | --- | --- |
| 🥇嗷嗚金牌✨ | DNS 失败 | `https://gh.halonice.com/https://github.com/franksun1211/TXT/raw/main/TVbox/VS194-SU147/drpy_js/金牌.py` |
| [367ms|直播] ️​雷子 | 疑似失效(404/410，重试仍失败) | `https://pan.29o.cn/down.php/2897f8eeef055ff1cde206111571d8fd.py` |

## 呱哥线路-hawk.json

- 站点 434，保留 434，剔除 0，改写名字 9
- 最快：🌇｜哔哩｜直播 68ms，☁云霄丨栏目丨PY 92ms，☁云霄丨兄弟丨PY 93ms，雪落 104ms，🏠短剧┃搜1 104ms
- 最慢：💝分享皮皮 1417ms，🍎红果丨短剧爽看 1115ms，🦋 YOUTUBE[PY] 1064ms，我的哔哩 980ms，枫叶 910ms

失效 / 连不上（2 个，最多列 40）：

| 站点 | 原因 | 接口 |
| --- | --- | --- |
| 🥇嗷嗚金牌✨ | DNS 失败 | `https://gh.halonice.com/https://github.com/franksun1211/TXT/raw/main/TVbox/VS194-SU147/drpy_js/金牌.py` |
| [367ms|直播] ️​雷子 | 疑似失效(404/410，重试仍失败) | `https://pan.29o.cn/down.php/2897f8eeef055ff1cde206111571d8fd.py` |

## 呱哥线路.json

- 站点 720，保留 720，剔除 0，改写名字 33
- 最快：☁云霄丨短剧丨JS 41ms，永乐 54ms，💕jkun(直连) 63ms，🌇｜哔哩｜直播 68ms，[71ms|直播] 👖裤佬丨Emby丨JS 71ms
- 最慢：🚀奶香 10362ms，62-秒播 1707ms，👭人人2👭 1563ms，如意云 1473ms，如意｜采集 1451ms

失效 / 连不上（14 个，最多列 40）：

| 站点 | 原因 | 接口 |
| --- | --- | --- |
| [590ms|5] 豆瓣影视 | DNS 失败 | `https://caiji.dbzy5.com/api.php/provide/vod/from/dbm3u8/at/xml/` |
| [322ms|我的] 豆瓣采集2 | DNS 失败 | `https://caiji.dbzy5.com/api.php/provide/vod/from/dbm3u8/at/json/` |
| 🎫官采┃[采集] | DNS 失败 | `https://cj.jusj.top/api.php/provide/vod/?ac=list` |
| 💻电视直播 | DNS 失败 | `https://gh.halonice.com/https://github.com/c120487/00/raw/main/api/直播转点播.js` |
| 儿童┃启蒙 | DNS 失败 | `https://ghp.ci/raw.githubusercontent.com/fantaiying7/EXT/refs/heads/main/drpy2.min.js` |
| 🥇嗷嗚金牌✨ | DNS 失败 | `https://gh.halonice.com/https://github.com/franksun1211/TXT/raw/main/TVbox/VS194-SU147/drpy_js/金牌.py` |
| 嗷呜剧(坏了) | DNS 失败 | `https://newtv.ggff.net/jubaba?token=fhJadO1R` |
| [367ms|直播] ️​雷子 | 疑似失效(404/410，重试仍失败) | `https://pan.29o.cn/down.php/2897f8eeef055ff1cde206111571d8fd.py` |
| 👭玩偶聚合👭 | 拒绝连接 | `http://101.42.104.195:7123/api/tvbox/source/2050160339265261568?token=OLFNw46CpJpG9fP2Y2zBW0tvbcLJ9Si2` |
| 日出|自定 | 超时 | `http://64.90.4.187:25252/仅供测试/lib/drpy2.min.js` |
| 落日|自定 | 超时 | `http://64.90.4.187:25252/仅供测试/lib/drpy2.min.js` |
| 晚霞|自定 | 超时 | `http://64.90.4.187:25252/仅供测试/lib/drpy2.min.js` |
| 朝阳|自定 | 超时 | `http://64.90.4.187:25252/仅供测试/lib/drpy2.min.js` |
| Clun📚在线·茅台 | 采集 | TLS 证书错误 | `https://mtzy.me/api.php/provide/vod/` |
