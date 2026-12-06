#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
guage-line 线路测活 + 延迟重排

做三件事：
  1. 并发探测每个站点 api 的 HTTP 可达性与响应延迟（超时 / 重试 / 伪装 UA，尽量不误杀）；
  2. 改写站点名里的延迟标记（如 "[367ms|直播] 雷子" → "[128ms|直播] 雷子"），
     并保留原有标签（|直播、|zy、|5 …）；没标记的站点默认不新增标记；
  3. 按延迟从低到高重排，同组内做「稳位重排」：只把测出延迟的站点互相交换位置，
     没测到（超时 / 内置 py_ 聚合通）的站点留在原位置，避免一网络异常就把整表打乱。

失效站点不会静默删掉：默认全部保留，只写进报告；确实要剔除时用 --drop-gone
（404/410 这类确定性失效）或 --drop-unreachable（连不上：超时 / DNS / 拒绝）。

默认只读：不加 --apply 不会写任何站点配置文件。产物落在 --out-dir（--apply 时）
和 --report-dir（默认写报告）。

只用标准库，Python 3.8+，可直接在 GitHub Actions 里跑。

常用：
    python3 scripts/check_lines.py --dry-run                 # 只测、只出报告
    python3 scripts/check_lines.py --apply                   # 另外把重排结果写到 dist/
    python3 scripts/check_lines.py --files 呱哥线路.json --limit 50 --timeout 6
"""

from __future__ import annotations

import argparse
import concurrent.futures as futures
import datetime as dt
import glob
import http.client
import json
import os
import platform
import re
import socket
import ssl
import sys
import time
import urllib.parse
from dataclasses import dataclass, field, asdict

# ---------------------------------------------------------------------------
# 站点名里的延迟标记，例如：[367ms|直播] 雷子 / [1.2s|zy] 🍊19
# ---------------------------------------------------------------------------
MARK_RE = re.compile(r"^\s*\[(\d+(?:\.\d+)?)\s*(ms|s)\s*((?:\|[^\]]*)?)\]\s*")

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept": "*/*",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    "Range": "bytes=0-4095",
    "Connection": "close",
}

# 探测结果分类
OK = ("ok",)                      # 2xx / 3xx：正常
BLOCKED = ("blocked",)            # 401/403/407/429/451：服务器活着，只是拦了
SERVER = ("server",)              # 5xx：服务器活着，自己出错
GONE = ("gone",)                  # 404/410：确定性失效（文件/接口没了）
UNREACHABLE = ("timeout", "dns", "refused", "reset", "tls", "error")
UNCHECKABLE = ("uncheckable",)    # py_ 这类内置聚合通，没有可测 URL
RESPONSE_KINDS = OK + BLOCKED + SERVER + GONE

RETRY_KINDS = {"timeout", "dns", "refused", "reset", "tls", "error", "gone", "server"}

KIND_LABEL = {
    "ok": "正常",
    "blocked": "被拦(403/429)",
    "server": "服务器错误(5xx)",
    "gone": "疑似失效(404/410，重试仍失败)",
    "timeout": "超时",
    "dns": "DNS 失败",
    "refused": "拒绝连接",
    "reset": "连接被重置",
    "tls": "TLS 证书错误",
    "error": "其他错误",
    "uncheckable": "不可测(内置)",
}


# ---------------------------------------------------------------------------
# 探测
# ---------------------------------------------------------------------------
@dataclass
class Probe:
    url: str
    kind: str
    ms: float | None = None
    status: int | None = None
    detail: str = ""

    @property
    def responded(self) -> bool:
        """服务器是否给了 HTTP 响应（延迟有意义，可以参与排序/改标记）。"""
        return self.kind in RESPONSE_KINDS

    @property
    def sortable(self) -> bool:
        """只有真正拿到内容的 2xx/3xx 才参与排序：403/5xx 的耗时说明不了线路快慢。"""
        return self.kind in OK

    @property
    def usable_latency(self) -> bool:
        """只有 2xx/3xx 的延迟才写进名字，403/5xx 的耗时不代表线路质量。"""
        return self.kind in OK


def split_url(api: str):
    """返回 (scheme, host, port, path) ；不可测返回 None。"""
    if not api or api.startswith("py_"):
        return None
    try:
        u = urllib.parse.urlsplit(api.strip())
    except ValueError:
        return None
    if u.scheme not in ("http", "https") or not u.hostname:
        return None
    try:
        host = u.hostname.encode("idna").decode("ascii")
    except UnicodeError:
        return None
    port = u.port or (443 if u.scheme == "https" else 80)
    # 中文 / 空格 / emoji 必须转义，否则 http.client 会抛 UnicodeEncodeError；
    # path 和 query 分开转义，免得把 "?" 也编码掉导致整条 URL 404
    safe = "/%:@!$&'()*+,;=~-._"
    path = urllib.parse.quote(u.path or "/", safe=safe)
    if u.query:
        path += "?" + urllib.parse.quote(u.query, safe=safe + "?")
    return u.scheme, host, port, path


def _probe_once(api: str, timeout: float) -> Probe:
    parts = split_url(api)
    if parts is None:
        return Probe(api, "uncheckable")
    scheme, host, port, path = parts
    conn = None
    started = time.perf_counter()
    try:
        if scheme == "https":
            conn = http.client.HTTPSConnection(
                host, port, timeout=timeout, context=ssl._create_unverified_context()
            )
        else:
            conn = http.client.HTTPConnection(host, port, timeout=timeout)
        conn.request("GET", path, headers=HEADERS)
        resp = conn.getresponse()
        status = resp.status
        try:
            resp.read(2048)  # 只读到首块，测首包延迟
        except Exception:
            pass
        ms = (time.perf_counter() - started) * 1000
        if 200 <= status < 400:
            return Probe(api, "ok", ms, status)
        if status in (401, 403, 407, 429, 451):
            return Probe(api, "blocked", ms, status)
        if status in (404, 410):
            return Probe(api, "gone", ms, status)
        if status >= 500:
            return Probe(api, "server", ms, status)
        # 400/405/406/501 之类：服务器在，只是不接受这个请求
        return Probe(api, "blocked", ms, status)
    except socket.gaierror as e:
        return Probe(api, "dns", detail=str(e)[:120])
    except (socket.timeout, TimeoutError):
        return Probe(api, "timeout", detail=f">{timeout}s 无响应")
    except ConnectionRefusedError as e:
        return Probe(api, "refused", detail=str(e)[:120])
    except (ConnectionResetError, ConnectionAbortedError, BrokenPipeError) as e:
        return Probe(api, "reset", detail=str(e)[:120])
    except ssl.SSLError as e:
        return Probe(api, "tls", detail=str(e)[:120])
    except Exception as e:  # http.client 的 BadStatusLine 等
        return Probe(api, "error", detail=f"{type(e).__name__}: {e}"[:120])
    finally:
        if conn is not None:
            try:
                conn.close()
            except Exception:
                pass


def probe(api: str, timeout: float, retries: int) -> Probe:
    """探测一个 URL：成功即返回；超时/404 等会重试，404 至少确认 3 次才认死。

    CDN 边缘节点偶尔会给一次 404（实测 api.juliang.live 会这样），
    所以「确定失效」不能只凭一次响应。
    """
    best: Probe | None = None
    tries = 0
    while True:
        tries += 1
        r = _probe_once(api, timeout)
        if r.kind in OK:
            return r
        if best is None:
            best = r
        elif r.responded and not best.responded:
            best = r
        elif r.responded and best.responded and r.kind in SERVER and best.kind in GONE:
            best = r
        if r.kind not in RETRY_KINDS:
            return best
        more = tries < max(1, retries)
        if r.kind in GONE and tries < max(3, retries):
            more = True          # 404/410 多确认一次
        if not more:
            return best
        time.sleep(min(2.0, 0.6 * tries))


# ---------------------------------------------------------------------------
# 站点名改写
# ---------------------------------------------------------------------------
def rewrite_name(name: str, ms: float | None, annotate: str) -> str:
    """按 annotate=existing/all/none 更新名字里的延迟标记。"""
    if annotate == "none" or ms is None:
        return name
    m = MARK_RE.match(name)
    if m:
        tag = m.group(3) or ""          # 保留 "|直播" 这类标签
        rest = name[m.end():]
        return f"[{int(round(ms))}ms{tag}] {rest}"
    if annotate == "all":
        return f"[{int(round(ms))}ms] {name}"
    return name


# ---------------------------------------------------------------------------
# 重排
# ---------------------------------------------------------------------------
def group_key(site: dict) -> str:
    return site.get("group") or site.get("category") or ""


def reorder(entries: list, mode: str) -> list:
    """
    entries: [{"site": dict, "probe": Probe}]
    mode=group  同组内稳位重排（默认）：测到的站点按延迟互换位置，没测到的不动
    mode=global 全表按延迟排序，没测到的排最后
    mode=none   不排序
    """
    if mode == "none":
        return entries
    if mode == "global":
        return sorted(
            entries,
            key=lambda e: (0, e["probe"].ms) if e["probe"].sortable else (1, 0),
        )
    # group：按 group 连续段切块
    out: list = []
    start = 0
    while start < len(entries):
        key = group_key(entries[start]["site"])
        end = start + 1
        while end < len(entries) and group_key(entries[end]["site"]) == key:
            end += 1
        block = entries[start:end]
        slots = [i for i, e in enumerate(block) if e["probe"].sortable]
        ranked = sorted(slots, key=lambda i: block[i]["probe"].ms)  # type: ignore[arg-type]
        new_block = block[:]
        for slot, src in zip(slots, ranked):
            new_block[slot] = block[src]
        out.extend(new_block)
        start = end
    return out


# ---------------------------------------------------------------------------
# 文件读写
# ---------------------------------------------------------------------------
def detect_indent(text: str) -> int:
    for line in text.splitlines()[1:6]:
        if line.startswith("  "):
            return 2
        if line.startswith(" "):
            return 1
    return 2


def pct(values: list, q: float) -> float | None:
    if not values:
        return None
    v = sorted(values)
    idx = min(len(v) - 1, max(0, int(round(q * (len(v) - 1)))))
    return v[idx]


def process_file(path: str, probes: dict, args) -> dict:
    raw = open(path, "r", encoding="utf-8").read()
    indent = detect_indent(raw)
    doc = json.loads(raw)
    sites = doc.get("sites") or []

    entries = []
    for site in sites:
        api = site.get("api", "")
        entries.append({"site": site, "probe": probes.get(api) or Probe(api, "uncheckable")})

    # 1) 失效剔除（默认不剔除）
    kept, dropped = [], []
    for e in entries:
        kind = e["probe"].kind
        if (args.drop_gone and kind in GONE) or (args.drop_unreachable and kind in UNREACHABLE):
            dropped.append(e)
        else:
            kept.append(e)

    # 2) 重排
    kept = reorder(kept, args.sort)

    # 3) 改名字里的延迟标记
    renamed = 0
    for e in kept:
        p = e["probe"]
        if not p.usable_latency:
            continue
        old = e["site"].get("name", "")
        new = rewrite_name(old, p.ms, args.annotate)
        if new != old:
            e["site"]["name"] = new
            renamed += 1

    new_sites = [e["site"] for e in kept]

    stats = summarize(path, entries, kept, dropped, args)
    stats["renamed"] = renamed
    stats["indent"] = indent
    stats["changed"] = new_sites != sites

    if args.apply:
        out_doc = dict(doc)
        out_doc["sites"] = new_sites
        if "updated_at" in out_doc:
            out_doc["updated_at"] = dt.datetime.now().astimezone().isoformat(timespec="seconds")
        os.makedirs(args.out_dir, exist_ok=True)
        out_path = os.path.join(args.out_dir, os.path.basename(path))
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(out_doc, f, ensure_ascii=False, indent=indent)
        stats["out"] = out_path

    stats["_kept"] = kept
    stats["_dropped"] = dropped
    return stats


def summarize(path: str, entries: list, kept: list, dropped: list, args) -> dict:
    count = {k: 0 for k in KIND_LABEL}
    for e in entries:
        count[e["probe"].kind] = count.get(e["probe"].kind, 0) + 1
    lat = [e["probe"].ms for e in entries if e["probe"].usable_latency]
    failure = [e for e in entries if e["probe"].kind in GONE + UNREACHABLE]
    failure.sort(key=lambda e: (e["probe"].kind, e["probe"].ms or 1e9))
    fastest = sorted(
        (e for e in entries if e["probe"].usable_latency), key=lambda e: e["probe"].ms
    )[:10]
    slowest = sorted(
        (e for e in entries if e["probe"].usable_latency), key=lambda e: -e["probe"].ms
    )[:10]
    return {
        "file": os.path.basename(path),
        "total": len(entries),
        "ok": count["ok"],
        "blocked": count["blocked"],
        "server": count["server"],
        "gone": count["gone"],
        "timeout": count["timeout"],
        "unreachable": sum(count[k] for k in UNREACHABLE),
        "uncheckable": count["uncheckable"],
        "median_ms": round(pct(lat, 0.5), 1) if lat else None,
        "p90_ms": round(pct(lat, 0.9), 1) if lat else None,
        "kept": len(kept),
        "dropped": len(dropped),
        "fastest": [
            {"name": e["site"].get("name", ""), "api": e["site"].get("api", ""), "ms": round(e["probe"].ms or 0)}
            for e in fastest
        ],
        "slowest": [
            {"name": e["site"].get("name", ""), "api": e["site"].get("api", ""), "ms": round(e["probe"].ms or 0)}
            for e in slowest
        ],
        "failures": [
            {
                "name": e["site"].get("name", ""),
                "api": e["site"].get("api", ""),
                "kind": e["probe"].kind,
                "reason": KIND_LABEL.get(e["probe"].kind, e["probe"].kind),
                "detail": e["probe"].detail,
            }
            for e in failure[: args.max_failures]
        ],
        "failure_total": len(failure),
    }


# ---------------------------------------------------------------------------
# 报告
# ---------------------------------------------------------------------------
def write_reports(results: list, args, elapsed: float, probed: int, recovered: list | None = None) -> None:
    os.makedirs(args.report_dir, exist_ok=True)
    now = dt.datetime.now().astimezone()
    clean = []
    for r in results:
        clean.append({k: v for k, v in r.items() if not k.startswith("_")})

    payload = {
        "generated_at": now.isoformat(timespec="seconds"),
        "host": socket.gethostname(),
        "platform": f"{platform.system()} {platform.release()} / Python {platform.python_version()}",
        "params": {
            "timeout": args.timeout,
            "retries": args.retries,
            "workers": args.workers,
            "sort": args.sort,
            "annotate": args.annotate,
            "drop_gone": args.drop_gone,
            "drop_unreachable": args.drop_unreachable,
            "apply": args.apply,
        },
        "unique_urls_probed": probed,
        "recovered_on_verify": len(recovered or []),
        "elapsed_s": round(elapsed, 1),
        "files": clean,
        "totals": {
            key: sum(r[key] for r in clean)
            for key in ("total", "ok", "blocked", "server", "gone", "timeout", "unreachable",
                        "uncheckable", "kept", "dropped", "renamed", "failure_total")
        },
    }
    with open(os.path.join(args.report_dir, "report.json"), "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    t = payload["totals"]
    lines = [
        "# guage-line 测活报告",
        "",
        f"- 生成时间：{now.strftime('%Y-%m-%d %H:%M:%S %z')}",
        f"- 运行环境：{payload['platform']} @ {payload['host']}",
        f"- 参数：timeout={args.timeout}s / retries={args.retries} / workers={args.workers} / "
        f"sort={args.sort} / annotate={args.annotate} / apply={args.apply}",
        f"- 去重后实际探测 URL：{probed} 个，耗时 {elapsed:.1f}s"
        + (f"，低并发复核后恢复正常 {len(recovered)} 个" if recovered else ""),
        "",
        "## 总览",
        "",
        "| 文件 | 站点 | 正常 | 被拦 | 5xx | 404/410 | 超时 | 连不上 | 不可测 | 中位延迟 | P90 | 改名 |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for r in clean:
        lines.append(
            f"| {r['file']} | {r['total']} | {r['ok']} | {r['blocked']} | {r['server']} | "
            f"{r['gone']} | {r['timeout']} | {r['unreachable']} | {r['uncheckable']} | "
            f"{r['median_ms'] if r['median_ms'] is not None else '-'} | "
            f"{r['p90_ms'] if r['p90_ms'] is not None else '-'} | {r['renamed']} |"
        )
    lines += [
        f"| **合计** | {t['total']} | {t['ok']} | {t['blocked']} | {t['server']} | {t['gone']} | "
        f"{t['timeout']} | {t['unreachable']} | {t['uncheckable']} | | | {t['renamed']} |",
        "",
        "> 「被拦」「5xx」算在线（服务器有响应，多半是反爬/地域限制），不删不改名；",
        "> 「404/410」和「超时 / DNS / 拒绝」列在失效报告里，默认保留不删，只在你要求时剔除。",
        "",
    ]

    for r in clean:
        lines += [f"## {r['file']}", ""]
        lines.append(f"- 站点 {r['total']}，保留 {r['kept']}，剔除 {r['dropped']}，改写名字 {r['renamed']}")
        if r["fastest"]:
            lines.append("- 最快：" + "，".join(f"{x['name']} {x['ms']}ms" for x in r["fastest"][:5]))
        if r["slowest"]:
            lines.append("- 最慢：" + "，".join(f"{x['name']} {x['ms']}ms" for x in r["slowest"][:5]))
        if r["failure_total"]:
            lines.append("")
            lines.append(f"失效 / 连不上（{r['failure_total']} 个，最多列 {args.max_failures}）：")
            lines.append("")
            lines.append("| 站点 | 原因 | 接口 |")
            lines.append("| --- | --- | --- |")
            for x in r["failures"]:
                api = x["api"]
                lines.append(f"| {x['name']} | {x['reason']} | `{api[:110]}` |")
        lines.append("")

    with open(os.path.join(args.report_dir, "report.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------
def main(argv=None) -> int:
    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ap = argparse.ArgumentParser(description="guage-line 线路测活 + 延迟重排")
    ap.add_argument("--files", nargs="*", default=None,
                    help="要处理的 JSON（相对仓库根），默认仓库根下所有 *.json")
    ap.add_argument("--out-dir", default="dist", help="--apply 时输出目录（默认 dist/）")
    ap.add_argument("--report-dir", default="health", help="报告目录（默认 health/）")
    ap.add_argument("--apply", action="store_true",
                    help="写入重排后的站点配置（绝不覆盖仓库根的原配置，只写到 --out-dir）")
    ap.add_argument("--dry-run", action="store_true", help="只测活出报告，不写配置（默认行为）")
    ap.add_argument("--timeout", type=float, default=10.0, help="单次请求超时秒数（默认 10）")
    ap.add_argument("--retries", type=int, default=3, help="每个 URL 最多尝试次数（默认 3）")
    ap.add_argument("--workers", type=int, default=16, help="并发线程数（默认 16）")
    ap.add_argument("--verify-workers", type=int, default=4,
                    help="失败站点低并发复核线程数（默认 4，0 表示不复核）")
    ap.add_argument("--sort", choices=["group", "global", "none"], default="group",
                    help="排序方式：group=同组稳位重排（默认），global=全表，none=不排")
    ap.add_argument("--annotate", choices=["existing", "all", "none"], default="existing",
                    help="改名字标记：existing=只改已有标记（默认），all=没标记也加，none=不改")
    ap.add_argument("--drop-gone", action="store_true", help="剔除 404/410 确定性失效站点")
    ap.add_argument("--drop-unreachable", action="store_true",
                    help="剔除超时/DNS/拒绝等连不上的站点（比 --drop-gone 激进）")
    ap.add_argument("--limit", type=int, default=0, help="每个文件只测前 N 个站点（试跑用）")
    ap.add_argument("--only", default="", help="只处理名字/接口包含该子串的站点（试跑用）")
    ap.add_argument("--max-failures", type=int, default=40, help="报告里每个文件最多列多少条失效")
    ap.add_argument("--no-report", action="store_true", help="不写报告文件")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args(argv)

    if args.dry_run:
        args.apply = False

    if args.files:
        files = [f if os.path.isabs(f) else os.path.join(repo_root, f) for f in args.files]
    else:
        files = sorted(
            p for p in glob.glob(os.path.join(repo_root, "*.json"))
            if not p.startswith(os.path.join(repo_root, args.out_dir))
        )
    files = [f for f in files if os.path.isfile(f)]
    if not files:
        print("没有找到要处理的 JSON 文件", file=sys.stderr)
        return 2

    # 先把所有站点读出来，去重后只探一次
    docs = {}
    urls: list[str] = []
    seen = set()
    for path in files:
        doc = json.load(open(path, "r", encoding="utf-8"))
        sites = doc.get("sites") or []
        if args.only:
            sites = [s for s in sites if args.only in (s.get("name", "") + s.get("api", ""))]
        if args.limit:
            sites = sites[: args.limit]
        docs[path] = sites
        for s in sites:
            api = s.get("api", "")
            if api not in seen and split_url(api) is not None:
                seen.add(api)
                urls.append(api)

    if not args.quiet:
        print(f"文件 {len(files)} 个，站点 {sum(len(v) for v in docs.values())} 个，"
              f"去重后待测 URL {len(urls)} 个，并发 {args.workers}", flush=True)

    started = time.time()
    probes: dict[str, Probe] = {}
    done = 0
    with futures.ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        futs = {pool.submit(probe, u, args.timeout, args.retries): u for u in urls}
        for fut in futures.as_completed(futs):
            u = futs[fut]
            probes[u] = fut.result()
            done += 1
            if not args.quiet and done % 100 == 0:
                print(f"  已测 {done}/{len(urls)}", flush=True)
    elapsed = time.time() - started

    # 失败站点低并发复核一遍：并发高时本地/网络会偶发 RST，不能凭这个就判死
    recovered = []
    fails = [u for u, p in probes.items() if p.kind in UNREACHABLE + GONE]
    if fails and args.verify_workers > 0:
        if not args.quiet:
            print(f"复核 {len(fails)} 个失败站点（低并发复测）…", flush=True)
        with futures.ThreadPoolExecutor(max_workers=args.verify_workers) as pool:
            futs = {pool.submit(probe, u, args.timeout + 5, max(2, args.retries)): u for u in fails}
            for fut in futures.as_completed(futs):
                u = futs[fut]
                p = fut.result()
                if p.kind in OK or (p.responded and not probes[u].responded):
                    probes[u] = p
                    recovered.append(u)
        if not args.quiet:
            print(f"  复核后恢复正常 {len(recovered)} 个", flush=True)

    results = []
    for path in files:
        # process_file 内部会重新读一次完整文件；这里只替换站点切片不划算，
        # 所以 --only/--limit 时以切片结果临时成文件再处理。
        if args.only or args.limit:
            results.append(process_subset(path, docs[path], probes, args))
        else:
            results.append(process_file(path, probes, args))

    elapsed = time.time() - started
    if not args.no_report:
        write_reports(results, args, elapsed, len(urls), recovered)

    if not args.quiet:
        print(f"\n耗时 {elapsed:.1f}s")
        for r in results:
            print(f"  {r['file']:<22} 站点 {r['total']:>4}  正常 {r['ok']:>4}  被拦 {r['blocked']:>3}  "
                  f"5xx {r['server']:>3}  404 {r['gone']:>3}  超时 {r['timeout']:>3}  "
                  f"连不上 {r['unreachable']:>3}  不可测 {r['uncheckable']:>3}  改名 {r['renamed']:>3}"
                  + (f"  → {r['out']}" if r.get("out") else ""))
    return 0


def process_subset(path: str, sites: list, probes: dict, args) -> dict:
    """--only / --limit 的时候只处理选中的站点，不写文件（避免截断配置）。"""
    entries = [{"site": dict(s), "probe": probes.get(s.get("api", "")) or Probe("", "uncheckable")}
               for s in sites]
    kept = reorder(entries, args.sort)
    renamed = 0
    for e in kept:
        p = e["probe"]
        if p.usable_latency:
            new = rewrite_name(e["site"].get("name", ""), p.ms, args.annotate)
            if new != e["site"].get("name", ""):
                e["site"]["name"] = new
                renamed += 1
    stats = summarize(path, entries, kept, [], args)
    stats["renamed"] = renamed
    stats["changed"] = False
    return stats


if __name__ == "__main__":
    sys.exit(main())
