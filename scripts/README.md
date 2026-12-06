# scripts/check_lines.py — 线路测活 + 延迟重排

把仓库根目录里 TVBox 线路配置（`呱哥线路.json`、`guage-hamo.json`、`guage-hawk.json`、
`呱哥线路-hawk.json`、`2X-TVBox线路.json` …）的站点逐个测一遍活，把站点名里的延迟标记刷新成实测值，
按延迟从低到高重排，并输出一份失效报告。只用 Python 标准库，不需要装依赖。

## 它怎么判断「活」和「死」

| 结果 | 判定 | 处理 |
| --- | --- | --- |
| `正常` 2xx/3xx | 在线 | 用这次实测延迟改写名字标记，参与排序 |
| `被拦` 401/403/407/429/451 | 在线（服务器有响应，只是反爬 / 地域限制 / 要鉴权） | 不动名字、不删、不参与排序，只在报告里计数 |
| `服务器错误` 5xx | 在线（服务器自己在报错） | 同上 |
| `疑似失效` 404/410 | 接口或文件没了 | 进失效报告，**默认不删**；至少重试 3 次才下结论 |
| `超时` `DNS 失败` `拒绝连接` `连接被重置` `TLS 证书错误` | 连不上 | 进失效报告，**默认不删** |
| `不可测` | `api` 是 `py_xxx` 这类 App 内置聚合通，本地没有可测 URL | 原样保留，不参与排序 |

防误杀做了几件事：

- 默认 10s 超时、3 次尝试（404 也至少确认 3 次），失败后**再低并发复核一遍**（并发高时网络会偶发 RST，
  一度把正常站点判成「拒绝连接」，复核就是为了这个）；
- 403/429/5xx 一律算在线，绝不因为反爬就把站点写死；
- TLS 用不校验证书的连接，好站点的证书过期不影响测活；
- CDN 边缘偶尔会给一次假 404（实测 `api.juliang.live` 会这样），所以 404 只标「疑似」。

## 排序规则

- `--sort group`（默认）**同组稳位重排**：只在同一个 `group`（没有就用 `category`）内部，
  把测到延迟的站点按延迟从低到高互换位置；没测到（超时 / 404 / 内置通）的站点**留在原来的位置**。
  这样即使某次网络很差，整张表也不会被打乱。
- `--sort global`：全表按延迟排序，没测到的排最后（会打散分组，一般不建议）。
- `--sort none`：不排序，只刷新延迟标记和出报告。

名字标记：`[367ms|直播] 雷子` → `[128ms|直播] 雷子`，`|直播`、`|zy`、`|5` 这些标签原样保留。
`--annotate existing`（默认）只改本来就有标记的站点，`all` 给没标记的也加上 `[128ms]`，`none` 不改名字。

## 用法

```bash
# 只测活 + 出报告（默认就是 dry-run，不写任何配置）
python3 scripts/check_lines.py --dry-run

# 测活 + 把重排后的配置写到 dist/（不会碰仓库根的原配置）
python3 scripts/check_lines.py --apply

# 只测某个文件、只取前 50 个站点试水
python3 scripts/check_lines.py --files 呱哥线路.json --limit 50 --timeout 6

# 确认要剔除失效站点时
python3 scripts/check_lines.py --apply --drop-gone          # 只剔 404/410
python3 scripts/check_lines.py --apply --drop-unreachable   # 连超时一起剔（激进）
```

| 参数 | 默认 | 说明 |
| --- | --- | --- |
| `--files` | 仓库根所有 `*.json` | 要处理的文件 |
| `--apply` | 关 | 把结果写到 `--out-dir`，**绝不覆盖根目录原配置** |
| `--dry-run` | 开 | 只测活出报告 |
| `--out-dir` / `--report-dir` | `dist` / `health` | 输出目录 |
| `--timeout` / `--retries` / `--workers` | 10 / 3 / 16 | 超时秒、尝试次数、并发 |
| `--verify-workers` | 4 | 失败站点低并发复核线程数，0 = 不复核 |
| `--sort` | `group` | `group` / `global` / `none` |
| `--annotate` | `existing` | `existing` / `all` / `none` |
| `--drop-gone` / `--drop-unreachable` | 关 | 剔除失效站点 |
| `--limit` / `--only` | 空 | 试跑用：每文件前 N 条 / 名字或接口含子串 |

## 产物

- `dist/<原文件名>.json`：重排 + 刷新延迟标记后的配置，格式（缩进、字段、emoji）和原文件一致，
  只动 `sites` 的顺序和 `name`，有 `updated_at` 的文件会把它更新成运行时间。
- `health/report.json`：机器可读的完整统计（含全部失效站点）。
- `health/report.md`：给人看的统计表 + 失效清单。

## 应用到线上配置

脚本不会自己动根目录的配置。确认 `dist/` 里的结果没问题后，自己用 `git mv` / 复制过去提交即可：

```bash
cp dist/呱哥线路.json 呱哥线路.json
git add 呱哥线路.json && git commit -m "线路重排" && git push
```

## GitHub Actions

工作流本体在 `scripts/check-lines.workflow.yml`（没有直接放进 `.github/workflows/`，原因见下）。
**启用方法（30 秒）**：

1. 打开 https://github.com/zzz333444/guage-line/new/main?filename=.github/workflows/check-lines.yml
2. 把 `scripts/check-lines.workflow.yml` 的内容整段粘进去（去掉开头的 ⚠️ 注释也行），提交。

之后在 Actions 页面就能看到「测活重排（check-lines）」。

> 为什么没直接推：GitHub App 缺 `workflows` 权限，推送 `.github/workflows/**` 会被拒绝
> （`refusing to allow a GitHub App to create or update workflow ... without workflows permission`）。
> 要么按上面手动放一次，要么到 https://github.com/settings/installations 给 App 勾上
> Repository permissions → Workflows: Read and write。

跑起来之后：

- **定时**：每周一 03:00（北京时间）自动测活，把 `health/` 报告提交回来，不碰配置；
- **手动**：Actions → 测活重排 → Run workflow，可以勾选 `apply` 生成 `dist/` 线路文件并一起提交，
  还能选 `annotate` / `sort` / `drop` / 只跑某几个文件。

> 注意：GitHub 的 runner 在境外，测出来的延迟不等于国内网络。要拿国内真实延迟，
> 就在国内机器上本地跑，或者换国内 self-hosted runner；CI 的结果更适合看「哪些站点挂了」。

## 两个容易误判的地方

- **非 80/443 端口**：有些站点长这样 `http://64.90.4.187:25252/...`。在只放行常见端口的网络里
  （比如某些云主机 / 沙箱 / 公司出口），这类站点一律「拒绝连接」，但它在国内家庭宽带里其实是好的。
  报告里出现成片的「拒绝连接」且端口很奇怪时，先确认是不是自己的网络挡住了。
- **同一 IP 短时间反复跑**：会把不少站点打成 403（触发限流）。所以 `被拦` 只计数、不改名、不删；
  正常用法是每天/每周跑一次，别连续刷。

改了频率或想定时也生成 `dist/`，直接改 workflow 里的 `cron` 和 `APPLY_ON_SCHEDULE` 两处即可。
