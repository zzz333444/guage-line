# guage-line 测活报告

- 生成时间：2026-12-14 08:27:27 +0000
- 运行环境：Linux 7.0.0-1020-azure / Python 3.12.16 @ runnervm5g69j
- 参数：timeout=10.0s / retries=3 / workers=16 / sort=group / annotate=existing / apply=False
- 去重后实际探测 URL：622 个，耗时 95.8s

## 总览

| 文件 | 站点 | 正常 | 被拦 | 5xx | 404/410 | 超时 | 连不上 | 不可测 | 中位延迟 | P90 | 改名 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2X-TVBox线路.json | 23 | 23 | 0 | 0 | 0 | 0 | 0 | 0 | 480.0 | 1109.0 | 0 |
| guage-hamo.json | 433 | 428 | 1 | 3 | 0 | 0 | 1 | 0 | 184.3 | 276.3 | 9 |
| guage-hawk.json | 433 | 428 | 1 | 3 | 0 | 0 | 1 | 0 | 184.3 | 276.3 | 9 |
| 呱哥线路-hawk.json | 433 | 428 | 1 | 3 | 0 | 0 | 1 | 0 | 184.3 | 276.3 | 9 |
| 呱哥线路.json | 719 | 654 | 7 | 3 | 1 | 5 | 14 | 40 | 183.6 | 503.7 | 33 |
| **合计** | 2041 | 1961 | 10 | 12 | 1 | 5 | 17 | 40 | | | 60 |

> 「被拦」「5xx」算在线（服务器有响应，多半是反爬/地域限制），不删不改名；
> 「404/410」和「超时 / DNS / 拒绝」列在失效报告里，默认保留不删，只在你要求时剔除。

## 2X-TVBox线路.json

- 站点 23，保留 23，剔除 0，改写名字 0
- 最快：jkun资源 85ms，黄色仓库 137ms，玉兔资源 153ms，免费资源站 191ms，火速资源 203ms
- 最慢：奥斯卡资源 1226ms，番茄资源 1172ms，鲨鱼资源网 1109ms，番号资源 853ms，星夜资源站 748ms

## guage-hamo.json

- 站点 433，保留 433，剔除 0，改写名字 9
- 最快：华谊 • 影视 39ms，💥可可影视💥 56ms，💞努努影院💞 58ms，☁云霄丨华数丨影视 60ms，💥嘶哩动漫💥 60ms
- 最慢：💝分享皮皮 4987ms，🍎红果丨短剧爽看 3799ms，💝分享云集 1852ms，💖分享努努 1774ms，🦋 YOUTUBE[PY] 1102ms

失效 / 连不上（1 个，最多列 40）：

| 站点 | 原因 | 接口 |
| --- | --- | --- |
| 🥇嗷嗚金牌✨ | DNS 失败 | `https://gh.halonice.com/https://github.com/franksun1211/TXT/raw/main/TVbox/VS194-SU147/drpy_js/金牌.py` |

## guage-hawk.json

- 站点 433，保留 433，剔除 0，改写名字 9
- 最快：华谊 • 影视 39ms，💥可可影视💥 56ms，💞努努影院💞 58ms，☁云霄丨华数丨影视 60ms，💥嘶哩动漫💥 60ms
- 最慢：💝分享皮皮 4987ms，🍎红果丨短剧爽看 3799ms，💝分享云集 1852ms，💖分享努努 1774ms，🦋 YOUTUBE[PY] 1102ms

失效 / 连不上（1 个，最多列 40）：

| 站点 | 原因 | 接口 |
| --- | --- | --- |
| 🥇嗷嗚金牌✨ | DNS 失败 | `https://gh.halonice.com/https://github.com/franksun1211/TXT/raw/main/TVbox/VS194-SU147/drpy_js/金牌.py` |

## 呱哥线路-hawk.json

- 站点 433，保留 433，剔除 0，改写名字 9
- 最快：华谊 • 影视 39ms，💥可可影视💥 56ms，💞努努影院💞 58ms，☁云霄丨华数丨影视 60ms，💥嘶哩动漫💥 60ms
- 最慢：💝分享皮皮 4987ms，🍎红果丨短剧爽看 3799ms，💝分享云集 1852ms，💖分享努努 1774ms，🦋 YOUTUBE[PY] 1102ms

失效 / 连不上（1 个，最多列 40）：

| 站点 | 原因 | 接口 |
| --- | --- | --- |
| 🥇嗷嗚金牌✨ | DNS 失败 | `https://gh.halonice.com/https://github.com/franksun1211/TXT/raw/main/TVbox/VS194-SU147/drpy_js/金牌.py` |

## 呱哥线路.json

- 站点 719，保留 719，剔除 0，改写名字 33
- 最快：155 | 采集 27ms，华谊 • 影视 39ms，🎦聚合🔹短剧 44ms，310｜看球 52ms，☀荐片🔹蓝光 52ms
- 最慢：👭人人2👭 7264ms，💝分享皮皮 4987ms，👨‍👨‍👧亲子教育 4016ms，🍎红果丨短剧爽看 3799ms，如意云 2470ms

失效 / 连不上（15 个，最多列 40）：

| 站点 | 原因 | 接口 |
| --- | --- | --- |
| [590ms|5] 豆瓣影视 | DNS 失败 | `https://caiji.dbzy5.com/api.php/provide/vod/from/dbm3u8/at/xml/` |
| [322ms|我的] 豆瓣采集2 | DNS 失败 | `https://caiji.dbzy5.com/api.php/provide/vod/from/dbm3u8/at/json/` |
| 🎫官采┃[采集] | DNS 失败 | `https://cj.jusj.top/api.php/provide/vod/?ac=list` |
| 💻电视直播 | DNS 失败 | `https://gh.halonice.com/https://github.com/c120487/00/raw/main/api/直播转点播.js` |
| 儿童┃启蒙 | DNS 失败 | `https://ghp.ci/raw.githubusercontent.com/fantaiying7/EXT/refs/heads/main/drpy2.min.js` |
| 🥇嗷嗚金牌✨ | DNS 失败 | `https://gh.halonice.com/https://github.com/franksun1211/TXT/raw/main/TVbox/VS194-SU147/drpy_js/金牌.py` |
| 嗷呜剧(坏了) | DNS 失败 | `https://newtv.ggff.net/jubaba?token=fhJadO1R` |
| 🍀都司资源 | 疑似失效(404/410，重试仍失败) | `http://y.ds05.cn/zyapi.php` |
| 👭玩偶聚合👭 | 拒绝连接 | `http://101.42.104.195:7123/api/tvbox/source/2050160339265261568?token=OLFNw46CpJpG9fP2Y2zBW0tvbcLJ9Si2` |
| 👭音乐在线1👭 | 超时 | `http://jiduo.3116598.xyz/PHP/fytg.php` |
| 日出|自定 | 超时 | `http://64.90.4.187:25252/仅供测试/lib/drpy2.min.js` |
| 落日|自定 | 超时 | `http://64.90.4.187:25252/仅供测试/lib/drpy2.min.js` |
| 晚霞|自定 | 超时 | `http://64.90.4.187:25252/仅供测试/lib/drpy2.min.js` |
| 朝阳|自定 | 超时 | `http://64.90.4.187:25252/仅供测试/lib/drpy2.min.js` |
| Clun📚在线·茅台 | 采集 | TLS 证书错误 | `https://mtzy.me/api.php/provide/vod/` |
