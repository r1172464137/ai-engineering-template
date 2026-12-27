"""检查项目根文件、Markdown 本地链接和交付快照，可选检查多端目录与 i18n。仅使用 Python 标准库。"""

import argparse
import html
import json
import re
import sys
import unicodedata
from functools import cache
from pathlib import Path
from urllib.parse import unquote

ROOT_DOCS = ("README.md", "CHANGELOG.md", "SECURITY.md")
DEFAULT_PATHS = (*ROOT_DOCS, "AGENTS.md", "DESIGN.md", "docs", ".trellis/spec")
MULTI_APP_DIRS = {"apps", "crates", "deploy", "docs", "proto", "tests", "tools"}
LEGACY_APPS = {"web", "desktop", "android", "openwrt"}
TOOL_DIRS = {
    ".git", ".github", ".trellis", ".agents", ".cargo", ".venv", ".pytest_cache",
    ".ruff_cache", "__pycache__", "node_modules", "target", "dist", "build", "coverage",
}
PLACEHOLDER = re.compile(r"\{\{\s*([\w.-]+)\s*\}\}|\{([\w.-]+)\}")

FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
CODE = re.compile(r"(`+)(.+?)\1")
HEADING = re.compile(r"^ {0,3}#{1,6}[ \t]+(.+)")
DESTINATION = r"(?P<url><[^>]+>|(?:\\.|[^\s()\\]|\([^\s()]*\))+)"
LINK = re.compile(
    r"(?<!\\)\[(?P<label>(?:\\.|[^\]\\])*)\]\(\s*"
    + DESTINATION
    + r"""(?:\s+(?:"[^"]*"|'[^']*'|\([^)]*\)))?\s*\)"""
)
REFERENCE = re.compile(r"^ {0,3}\[[^\]]+\]:\s*" + DESTINATION + r"(?=\s|$)")
HTML_ANCHOR = re.compile(r"""<a\s+[^>]*?\b(?:id|name)=["']([^"']+)["']""", re.I)
EXTERNAL = re.compile(r"^(?:[a-zA-Z][a-zA-Z0-9+.-]*:|//)")


def heading_slug(title: str) -> str:
    title = re.sub(r"\s+#+\s*$", "", title)
    title = LINK.sub(r"\g<label>", title)
    title = re.sub(r"</?[a-zA-Z][^>]*>", "", title)
    title = re.sub(r"(?<!\w)(_+)(.+?)\1(?!\w)", r"\2", title)
    return "".join(
        char
        for char in html.unescape(title).strip().lower()
        if char in " -_" or unicodedata.category(char)[0] in "LMN"
    ).replace(" ", "-")


@cache
def markdown(path: Path) -> tuple[set[str], list[tuple[int, str]]]:
    headings = set()
    anchors = set()
    links = []
    fence = ""
    previous = ""
    for number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        if fence:
            if re.fullmatch(rf" {{0,3}}{fence[0]}{{{len(fence)},}}[ \t]*", line):
                fence = ""
            continue
        if opening := FENCE.match(line):
            fence = opening[1]
            previous = ""
            continue

        visible = CODE.sub("", line)
        anchors.update(HTML_ANCHOR.findall(visible))
        for match in (*LINK.finditer(visible), *REFERENCE.finditer(visible)):
            url = html.unescape(match["url"].strip("<>"))
            if not EXTERNAL.match(url):
                links.append((number, re.sub(r"\\([()])", r"\1", url)))

        heading = HEADING.match(line)
        if not heading and not (previous and re.fullmatch(r" {0,3}(?:=+|-+)[ \t]*", line)):
            previous = line.strip()
            continue
        title = heading[1] if heading else previous
        previous = ""
        base = heading_slug(title)
        slug = base
        suffix = 1
        while slug in headings:
            slug = f"{base}-{suffix}"
            suffix += 1
        headings.add(slug)
    return headings | anchors, links


def link_error(root: Path, source: Path, url: str) -> str | None:
    location, _, fragment = url.partition("#")
    path = unquote(location.partition("?")[0])
    target = source
    if path:
        base = root if path.startswith("/") else source.parent
        target = (base / path.lstrip("/")).resolve()
    if not target.is_relative_to(root):
        return "链接超出仓库"
    if not target.exists():
        return "目标不存在"
    if fragment and target.is_dir():
        target = target / "README.md"
    if fragment and target.suffix.lower() == ".md":
        if not target.is_file() or unquote(fragment) not in markdown(target)[0]:
            return "锚点不存在"
    return None


def locale_messages(path: Path) -> dict[tuple[str, ...], list[tuple[str, str]]]:
    messages = {}

    def visit(value: object, key: tuple[str, ...]) -> None:
        if isinstance(value, dict) and value:
            for name, child in value.items():
                visit(child, (*key, name))
            return
        if not key or not isinstance(value, str):
            raise ValueError(f"{'.'.join(key) or '<root>'} 应为非空对象或字符串叶节点")
        messages[key] = sorted(PLACEHOLDER.findall(value))

    visit(json.loads(path.read_text(encoding="utf-8-sig")), ())
    return messages


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--root", type=Path, default=Path(__file__).resolve().parents[1],
        help="仓库根目录，默认取脚本所在仓库",
    )
    parser.add_argument("--skip-license", action="store_true", help="跳过许可检查")
    notices = parser.add_mutually_exclusive_group()
    notices.add_argument("--require-notice", action="store_true", help="要求第三方声明")
    notices.add_argument("--skip-notice", action="store_true", help="跳过声明和快照中的声明")
    parser.add_argument("--snapshot", type=Path, help="核对快照内的根文件和 docs/ 文件")
    parser.add_argument("--multi-app", action="store_true", help="检查多端仓库顶层目录与旧路径")
    parser.add_argument("--i18n", type=Path, metavar="DIR", help="比对目录下各语言 JSON 的键与占位符")
    parser.add_argument("--paths", nargs="+", help="指定要扫描的 Markdown 文件或目录")
    args = parser.parse_args()
    root = args.root.resolve()
    if not root.is_dir():
        parser.error(f"项目根目录不存在或不是目录 {root}")

    errors = []
    files = {path.name for path in root.iterdir() if path.is_file()}
    root_files = files.intersection(ROOT_DOCS)
    if "README.md" not in root_files:
        errors.append("根目录缺少 README.md")
    if not args.skip_license:
        licenses = {name for name in files if name == "LICENSE" or name.startswith("LICENSE.")}
        if not licenses:
            errors.append("根目录缺少 LICENSE 或 LICENSE.*")
        root_files.update(licenses)
    if not args.skip_notice:
        notice_files = {
            name for name in files
            if name == "NOTICE" or name.startswith(("NOTICE.", "THIRD_PARTY_NOTICES"))
        }
        if args.require_notice and not notice_files:
            errors.append("根目录缺少 NOTICE、NOTICE.* 或 THIRD_PARTY_NOTICES*")
        root_files.update(notice_files)

    sources = set()
    for name in args.paths or DEFAULT_PATHS:
        path = (root / name).resolve()
        if not path.is_relative_to(root):
            errors.append(f"扫描路径超出仓库 {name}")
            continue
        if path.is_dir():
            sources.update(p for p in path.rglob("*.md") if p.is_file())
            continue
        if path.is_file() and path.suffix.lower() == ".md":
            sources.add(path)
            continue
        if args.paths:
            errors.append(f"找不到 Markdown 文件或目录 {name}")

    link_count = 0
    for source in sorted(sources):
        for number, url in markdown(source)[1]:
            link_count += 1
            if error := link_error(root, source, url):
                name = source.relative_to(root).as_posix()
                errors.append(f"{name}:{number} {error} {url}")

    summary = f"根文件 {len(root_files)} 个，Markdown {len(sources)} 个，本地链接 {link_count} 个"
    if args.multi_app:
        directories = {path.name for path in root.iterdir() if path.is_dir()}
        for name in sorted(directories & LEGACY_APPS):
            errors.append(f"旧目录 {name}/ 回流，请迁至 apps/{name}/")
        for name in sorted(directories - MULTI_APP_DIRS - TOOL_DIRS - LEGACY_APPS):
            errors.append(f"顶层目录 {name}/ 不在多端项目白名单中")
        summary += "，多端目录已检查"

    if args.i18n:
        directory = (root / args.i18n).resolve()
        if not directory.is_relative_to(root) or not directory.is_dir():
            parser.error(f"请指定仓库内的翻译目录 {args.i18n}")
        catalogs = sorted(directory.glob("*.json"))
        if len(catalogs) < 2:
            errors.append(f"{args.i18n} 至少需要两个语言 JSON 文件")
        for path in catalogs:
            try:
                messages = locale_messages(path)
            except ValueError as error:
                errors.append(f"{path.name} {error}")
                break
            if path == catalogs[0]:
                baseline = messages
                continue
            for key in sorted(baseline.keys() | messages.keys()):
                label = ".".join(key)
                if key not in messages:
                    errors.append(f"{path.name} 缺少键 {label}")
                    continue
                if key not in baseline:
                    errors.append(f"{path.name} 多出键 {label}")
                    continue
                if messages[key] != baseline[key]:
                    errors.append(f"{path.name} {label} 占位符与 {catalogs[0].name} 不一致")
        summary += f"，i18n {len(catalogs)} 个文件"

    if args.snapshot:
        snapshot = (root / args.snapshot).resolve()
        if not snapshot.is_dir():
            parser.error(f"快照目录不存在 {snapshot}")
        required = root_files | {
            path.relative_to(root).as_posix()
            for path in (root / "docs").rglob("*")
            if path.is_file()
        }
        for name in sorted(required):
            if not (snapshot / name).is_file():
                errors.append(f"快照缺少 {name}")
        summary += f"，快照文件 {len(required)} 个"

    if errors:
        for error in errors:
            print(f"FAIL {error}")
        return 1
    print(f"PASS {summary}")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    try:
        raise SystemExit(main())
    except (OSError, UnicodeError) as error:
        print(f"FAIL {error}")
        raise SystemExit(1)
