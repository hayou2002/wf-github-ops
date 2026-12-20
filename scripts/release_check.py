"""Read-only version inventory. Only --github queries GitHub, via authenticated gh GETs."""
import argparse
import base64
import concurrent.futures
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import zipfile


def command(*args):
    try:
        p = subprocess.run(args, capture_output=True, timeout=25,
                           env={**os.environ, 'GIT_OPTIONAL_LOCKS': '0', 'GH_PROMPT_DISABLED': '1'})
    except (OSError, subprocess.TimeoutExpired):
        return None
    return p.stdout.decode('utf8', 'replace').strip() if p.returncode == 0 else None


def github_name(url):
    match = re.fullmatch(r'(?:https://github\.com/|git@github\.com:|ssh://git@github\.com/)([\w.-]+/[\w.-]+?)(?:\.git)?/?', url or '', re.ASCII | re.I)
    if match and not {'.', '..'}.intersection(match[1].split('/')):
        return match[1]
    return None


def manifest(read):
    for file in ('SKILL.md', 'package.json', 'pyproject.toml'):
        raw = read(file)
        if raw is None:
            continue
        if file == 'SKILL.md':
            fm = re.match(r'\A---\s*\n(.*?)\n---(?:\s|$)', raw, re.S)
            if not fm:
                continue
            m = re.search(r'''(?m)^\s*version:\s*['"]?([\w.+-]+)''', fm[1])
            return file, m[1] if m else None
        try:
            if file == 'package.json':
                data = json.loads(raw)
            else:
                import tomllib
                data = tomllib.loads(raw)['project']
            return file, data.get('version') if isinstance(data, dict) else None
        except (ImportError, ValueError, KeyError):
            return file, None
    return None, None


def local(root):
    def read(name):
        try:
            return (root / name).read_text('utf-8-sig')
        except (OSError, UnicodeError):
            return None
    return manifest(read)


def github(repo, endpoint):
    raw = command('gh', 'api', '--hostname', 'github.com', '--method', 'GET', f'repos/{repo}/{endpoint}')
    try:
        result = json.loads(raw or 'null')
        return result if isinstance(result, dict) else {}
    except ValueError:
        return {}


def inspect(root, online=False, installed=None):
    root = root.resolve()
    def git(*args):
        return command('git', '-C', str(root), *args)
    file, version = local(root)
    row = dict(path=str(root), manifest=file, local=version, installed=None, notices=[])
    flags = row['notices']
    if installed:
        row['installed'] = local(installed)[1]
        if not row['installed']:
            flags.append('安装版本未知')
        elif version and version != row['installed']:
            flags.append('安装版本不同')
    if not (root / '.git').exists() or git('rev-parse', '--is-inside-work-tree') != 'true':
        flags.append('非独立仓库根，不能作为发布来源')
        return row
    sha = git('rev-parse', '--verify', 'HEAD')
    state = git('status', '--porcelain=v1', '--untracked-files=normal')
    repo = github_name(git('remote', 'get-url', 'origin'))
    committed = manifest(lambda n: git('show', 'HEAD:' + n))[1] if sha else None
    row.update(repo=repo, head=sha, committed=committed, branch=git('branch','--show-current'),
               changes=len(state.splitlines()) if state is not None else None,
               worktree=(root / '.git').is_file(), remote=None, release=None, github='未查询')
    if not sha or state is None:
        flags.append('提交或状态未知')
    if state:
        flags.append('有未提交改动')
    if not version:
        flags.append('版本需人工确认')
    elif version != committed:
        flags.append('工作区与 HEAD 版本不同')
    if not (root / 'README.md').is_file():
        flags.append('缺 README')
    elif version and file == 'SKILL.md':
        text = (root / 'README.md').read_text('utf8', errors='replace')
        m = re.search(r'(?:当前版本\s*`?|\*\*v)(\d+\.\d+\.\d+)', text)
        if m and m[1] != version:
            flags.append('README 标注版本不同')
        if 'assets/readme/hero.svg' in text and not (root / 'assets/readme/hero.svg').is_file():
            flags.append('Hero 引用缺文件')
    if not online:
        return row
    if not repo:
        flags.append('未识别 GitHub origin，跳过联网')
        return row
    head = github(repo, 'commits/HEAD').get('sha')
    latest = github(repo, 'releases/latest')
    row.update(remote_head=head, release=latest.get('tag_name'),
               assets=[a.get('name') for a in latest.get('assets', [])])
    if head and file:
        obj = github(repo, f'contents/{file}?ref={head}')
        if obj.get('encoding') == 'base64':
            try:
                raw = base64.b64decode(obj['content']).decode('utf-8-sig')
                row['remote'] = manifest(lambda n: raw if n == file else None)[1]
            except (KeyError, UnicodeError, ValueError):
                pass
    if head and sha and head != sha:
        flags.append('默认分支与 HEAD 提交不同，需确认方向')
    if version and row['remote'] and row['remote'] != version:
        flags.append('默认分支版本不同')
    if not row['release']:
        flags.append('Latest 缺失或不可读')
    elif version and row['release'].removeprefix('v') != version:
        flags.append('Latest 标签与本地不同')
    elif file == 'SKILL.md' and f"{repo.split('/')[-1]}-{version}.zip" not in row['assets']:
        flags.append('核对安装包命名与附件')
    row['github'] = '已查询' if head and row['remote'] and row['release'] else '信息不全'
    return row


def verify_zip(path, name, version):
    if not re.fullmatch(r'wf-[a-z0-9-]+', name):
        raise ValueError('工作流名称不合法')
    with zipfile.ZipFile(path) as archive:
        seen = set()
        for item in archive.infolist():
            parts = item.filename.rstrip('/').split('/')
            key = item.filename.rstrip('/').casefold()
            if (parts[0] != name or any(x in ('', '.', '..') or ':' in x or '\\' in x for x in parts)
                    or any(x.lower() in ('work', 'outputs', '.git', '.env') for x in parts[1:])
                    or key in seen or (item.external_attr >> 16) & 0o170000 == 0o120000):
                raise ValueError('异常路径、重复项、链接或非交付目录')
            seen.add(key)
        if archive.testzip():
            raise ValueError('ZIP 完整性异常')
        entry = archive.read(name + '/SKILL.md').decode('utf-8-sig')
        if not re.search(r'''(?m)^name:\s*['"]?''' + re.escape(name) + r'''['"]?\s*$''', entry.split('\n---', 1)[0]):
            raise ValueError('入口名称不符')
        if manifest(lambda n: entry if n == 'SKILL.md' else None)[1] != version:
            raise ValueError('版本不符')
        for ref in re.findall(r'\]\(([^)#\s]+)(?:#[^)]*)?\)', entry):
            if '://' not in ref and not ref.startswith('mailto:') and name + '/' + ref.removeprefix('./') not in archive.namelist():
                raise ValueError('入口引用缺失：' + ref)
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1048576), b''):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('roots', nargs='*', type=Path)
    parser.add_argument('--github', action='store_true')
    parser.add_argument('--installed', action='append', type=Path, default=[], help='按源码目录顺序逐个指定安装目录')
    parser.add_argument('--zip', nargs=3, metavar=('PATH','NAME','VERSION'))
    args = parser.parse_args()
    if args.zip:
        if args.roots or args.github or args.installed:
            parser.error('ZIP 自检请单独运行')
        try:
            print(verify_zip(Path(args.zip[0]), *args.zip[1:]))
            print("结论：ZIP 结构与入口检查通过（退出码 0）", file=sys.stderr)
        except (OSError, ValueError, KeyError, RuntimeError, zipfile.BadZipFile) as exc:
            parser.error(f"结论：ZIP 未通过（退出码 2）：{exc}")
        return
    if not args.roots or (args.installed and len(args.installed) != len(args.roots)):
        parser.error('请给出仓库根目录，安装目录如有须逐个配对')
    pairs = list(zip(args.roots, args.installed or [None] * len(args.roots)))
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        rows = list(pool.map(lambda pair: inspect(pair[0], args.github, pair[1]), pairs))
    for row in rows:
        if row.get('repo') and sum(r.get('repo','').lower() == row['repo'].lower() for r in rows if r.get('repo')) > 1:
            row['notices'].append('同源多目录，确认负责人及发布来源')
    print(json.dumps(rows, ensure_ascii=False, indent=2))
    flagged = sum(bool(r["notices"]) or r.get("github") == "信息不全" for r in rows)
    print(f"结论：已盘点 {len(rows)} 项，需复核 {flagged} 项（退出码 0，仅表示查询完成）", file=sys.stderr)


if __name__ == '__main__':
    main()
