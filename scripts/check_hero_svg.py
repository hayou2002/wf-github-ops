#!/usr/bin/env python3
"""README hero SVG 圆角安全检查（只依赖标准库）。

用法：
    py -3 scripts/check_hero_svg.py assets/readme/hero.svg [--json]

检查三件事：
1. 有 clipPath，且裁剪矩形带 rx。
2. 有元素使用这个 clipPath。
3. 裁剪组之外没有可见图形（装饰圆、光晕等最容易漏）。

通过：退出码 0；命中问题：1；跑不动：2。
最后验证：2026-12-06；用例：hana-casual-hide 与 wf-github-ops 的 hero.svg。
"""

from __future__ import annotations

import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

DRAWABLE = {
    "rect",
    "circle",
    "ellipse",
    "path",
    "polygon",
    "polyline",
    "line",
    "text",
    "image",
    "use",
}
IGNORED = {"defs", "title", "desc", "metadata", "style"}


def local(tag: str) -> str:
    return tag.split("}")[-1]


def clip_id(value: str | None) -> str | None:
    if not value or not value.startswith("url(#") or not value.endswith(")"):
        return None
    return value[5:-1]


def number(value: str | None) -> float:
    if not value:
        return 0.0
    try:
        return float(value.replace("px", "").strip())
    except ValueError:
        return 0.0


def main() -> int:
    args = [arg for arg in sys.argv[1:] if arg != "--json"]
    as_json = "--json" in sys.argv[1:]
    if len(args) != 1:
        print("用法：py -3 scripts/check_hero_svg.py <hero.svg> [--json]")
        print("结论：跑不动（退出码 2：参数数量不对）")
        return 2

    path = Path(args[0])
    root = ET.parse(path).getroot()
    issues: list[str] = []

    view = [number(part) for part in (root.get("viewBox") or "").replace(",", " ").split()]
    width = view[2] if len(view) == 4 else number(root.get("width"))
    height = view[3] if len(view) == 4 else number(root.get("height"))

    clips: dict[str, ET.Element] = {}
    for clip in root.iter():
        if local(clip.tag) != "clipPath":
            continue
        cid = clip.get("id")
        rect = next((child for child in clip if local(child.tag) == "rect"), None)
        if cid and rect is not None:
            clips[cid] = rect
    if not clips:
        issues.append("没有 clipPath，圆角外的装饰不会被裁掉")

    groups = [
        node
        for node in root.iter()
        if local(node.tag) == "g" and clip_id(node.get("clip-path"))
    ]
    if not groups:
        issues.append("没有使用 clip-path 的分组")

    used = set()
    for group in groups:
        cid = clip_id(group.get("clip-path"))
        if cid not in clips:
            issues.append(f"clip-path 指向不存在的 id：{cid}")
            continue
        used.add(cid)
        rect = clips[cid]
        if number(rect.get("rx")) <= 0:
            issues.append(f"clipPath {cid} 的矩形没有 rx")

        background = next(
            (
                child
                for child in group
                if local(child.tag) == "rect"
                and number(child.get("width")) > 0
                and number(child.get("height")) > 0
            ),
            None,
        )
        if background is None:
            issues.append(f"clipPath {cid} 的分组里没有背景矩形")
        else:
            if number(background.get("rx")) <= 0:
                issues.append("背景矩形没有 rx，四角会是直角")
            if width and number(background.get("width")) < width:
                issues.append("背景矩形没有铺满画布宽度")
            if height and number(background.get("height")) < height:
                issues.append("背景矩形没有铺满画布高度")

    def walk(node: ET.Element, inside_clip: bool) -> None:
        for child in node:
            tag = local(child.tag)
            if tag in IGNORED:
                continue
            if tag == "g" and clip_id(child.get("clip-path")):
                walk(child, True)
                continue
            if tag in DRAWABLE and not inside_clip:
                issues.append(f"<{tag}> 在 clip-path 组外，可能画到圆角外面")
            walk(child, inside_clip)

    walk(root, False)

    result = {
        "file": str(path),
        "ok": not issues,
        "clipPaths": sorted(used),
        "issues": issues,
    }
    if as_json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print("PASS" if result["ok"] else "FAIL", path)
        for issue in issues:
            print("-", issue)
        print(f"结论：{'通过' if result['ok'] else '未通过'}（退出码 {0 if result['ok'] else 1}：{len(issues)} 个问题）")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
