#!/usr/bin/env python3
"""GitHub REST 调用入口：token 只在内存里，不进入命令行、日志或输出。

退出码：
  0（通过：请求成功并已回读）
  1（命中：HTTP 4xx/5xx、响应不是预期 JSON）
  2（跑不动：缺 Python、取不到凭据、网络不可达、参数不对）

输出：stdout 只放 JSON；结论行走 stderr，例如
  结论：通过（退出码 0：GET /user 返回 1 个对象）

最后验证：2026-12-04，实测 get /user、create-repo 预演与 topics 预演。
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

API = "https://api.github.com"
UA = "wf-github-ops/gh_api"


def token_from_git() -> str:
    try:
        proc = subprocess.run(
            ["git", "credential", "fill"],
            input="protocol=https\nhost=github.com\n\n",
            capture_output=True,
            text=True,
            timeout=20,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise SystemExit(f"跑不动：无法调用 git credential（{exc}）") from exc
    if proc.returncode != 0:
        raise SystemExit("跑不动：git credential fill 失败，先在凭据管理器里配置 GitHub token")
    for line in proc.stdout.splitlines():
        if line.startswith("password="):
            value = line.split("=", 1)[1].strip()
            if value:
                return value
    raise SystemExit("跑不动：凭据里没有 password，先配置 GitHub token")


def get_token() -> str:
    import os

    value = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""
    return value.strip() or token_from_git()


def call(method: str, path: str, body: dict | None, dry_run: bool) -> dict:
    path = path if path.startswith("/") else f"/{path}"
    if dry_run:
        return {"dry_run": True, "method": method, "path": path, "body": body}
    token = get_token()
    data = None if body is None else json.dumps(body, ensure_ascii=False).encode("utf-8")
    request = urllib.request.Request(
        API + path,
        data=data,
        method=method,
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "User-Agent": UA,
        },
    )
    if data is not None:
        request.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            raw = response.read().decode("utf-8", "replace")
            status = response.status
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")[:800]
        print(json.dumps({"status": exc.code, "error": detail}, ensure_ascii=False, indent=2))
        return {"status": exc.code, "ok": False}
    except urllib.error.URLError as exc:
        raise SystemExit(f"跑不动：网络不可达（{exc.reason}）") from exc
    payload = json.loads(raw) if raw.strip() else {}
    if isinstance(payload, list):
        payload = {"items": payload, "_count": len(payload), "_status": status}
    elif isinstance(payload, dict):
        payload["_status"] = status
    else:
        payload = {"value": payload, "_status": status}
    return payload


def read_body(value: str | None, path: str | None) -> dict | None:
    if value:
        return json.loads(value)
    if path:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description="GitHub REST 调用；token 不进命令行")
    parser.add_argument("--dry-run", action="store_true", help="只打印请求，不联网")
    sub = parser.add_subparsers(dest="command", required=True)

    get = sub.add_parser("get", help="GET 一个路径")
    get.add_argument("path")

    request = sub.add_parser("request", help="自定义方法与路径")
    request.add_argument("method")
    request.add_argument("path")
    request.add_argument("--body")
    request.add_argument("--body-file")

    create = sub.add_parser("create-repo", help="新建仓库")
    create.add_argument("--name", required=True)
    create.add_argument("--description", default="")
    visibility = create.add_mutually_exclusive_group(required=True)
    visibility.add_argument("--private", action="store_true")
    visibility.add_argument("--public", dest="private", action="store_false")

    topics = sub.add_parser("topics", help="替换仓库 topics")
    topics.add_argument("--repo", required=True, help="owner/name")
    topics.add_argument("--names", required=True, help="逗号分隔")

    release = sub.add_parser("release", help="按已推送的 tag 建草稿 Release，不公开发布")
    release.add_argument("--repo", required=True, help="owner/name")
    release.add_argument("--tag", required=True)
    release.add_argument("--name", default="")
    release.add_argument("--body-file", required=True)

    args = parser.parse_args()
    try:
        if args.command == "get":
            result = call("GET", args.path, None, args.dry_run)
        elif args.command == "request":
            result = call(
                args.method.upper(),
                args.path,
                read_body(args.body, args.body_file),
                args.dry_run,
            )
        elif args.command == "create-repo":
            result = call(
                "POST",
                "/user/repos",
                {"name": args.name, "description": args.description, "private": args.private},
                args.dry_run,
            )
        elif args.command == "topics":
            names = [item.strip() for item in args.names.split(",") if item.strip()]
            result = call("PUT", f"/repos/{args.repo}/topics", {"names": names}, args.dry_run)
        else:
            body = Path(args.body_file).read_text(encoding="utf-8")
            result = call(
                "POST",
                f"/repos/{args.repo}/releases",
                {"tag_name": args.tag, "name": args.name or args.tag, "body": body, "draft": True},
                args.dry_run,
            )
    except json.JSONDecodeError as exc:
        raise SystemExit(f"跑不动：请求体不是合法 JSON（{exc}）") from exc
    print(json.dumps(result, ensure_ascii=False, indent=2))
    ok = bool(args.dry_run or result.get("ok", True))
    print(
        f"结论：{'通过' if ok else '命中'}（退出码 {0 if ok else 1}："
        f"{'预演' if args.dry_run else '请求'} {args.command}）",
        file=sys.stderr,
    )
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
