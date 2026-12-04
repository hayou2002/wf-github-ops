#!/usr/bin/env python3
"""优先用 gh CLI 执行 GitHub 操作；token 只从环境或凭据管理器注入，不打印。

用法：
  python scripts/gh_cli.py release list -R owner/repo
  python scripts/gh_cli.py repo create name --public --source . --push
  python scripts/gh_cli.py api repos/owner/repo/tags

退出码：
  0（通过：gh 执行成功）
  1（命中：gh 返回失败，尾部输出就是原因）
  2（跑不动：找不到 gh、取不到凭据）

最后验证：2026-12-04，实测 api user、release list。
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys

DEFAULT_GH = r"C:\Program Files\GitHub CLI\gh.exe"


def gh_path() -> str:
    return shutil.which("gh") or (DEFAULT_GH if os.path.isfile(DEFAULT_GH) else "")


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
        print(f"结论：跑不动（退出码 2：无法调用 git credential，{exc}）", file=sys.stderr)
        raise SystemExit(2) from exc
    for line in proc.stdout.splitlines():
        if line.startswith("password=") and line[9:].strip():
            return line[9:].strip()
    print("结论：跑不动（退出码 2：凭据里没有 GitHub token）", file=sys.stderr)
    raise SystemExit(2)


def main() -> int:
    binary = gh_path()
    if not binary:
        print("结论：跑不动（退出码 2：找不到 gh，请先安装 GitHub CLI）", file=sys.stderr)
        return 2
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN") or token_from_git()
    env = dict(os.environ)
    env["GH_TOKEN"] = token
    proc = subprocess.run([binary, *sys.argv[1:]], env=env)
    return proc.returncode


if __name__ == "__main__":
    sys.exit(main())
